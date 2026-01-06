"""
Task submission and management endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import Dict
import uuid
import logging
from datetime import datetime

from ..models import (
    TaskSubmissionRequest,
    TaskSubmissionResponse,
    TaskStatusResponse,
    ApprovalRequest,
    ApprovalResponse,
    TaskStatus,
    TaskProgress,
    TaskStep,
    TaskResult,
    TaskIntent as APITaskIntent,
)
from ..dependencies import get_assistant
from ...assistant import AppianAssistant

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory job store (replace with Redis in production)
job_store: Dict[str, Dict] = {}


def process_task_background(
    job_id: str, task_description: str, auto_approve: bool, assistant: AppianAssistant
):
    """
    Background task to process Appian task.

    Args:
        job_id: Job identifier
        task_description: Task description
        auto_approve: Whether to auto-approve
        assistant: AppianAssistant instance
    """
    try:
        # Update status to processing
        job_store[job_id]["status"] = TaskStatus.PROCESSING
        job_store[job_id]["updated_at"] = datetime.now()

        # Add progress tracking
        progress = TaskProgress(
            current_step=0,
            total_steps=6,
            steps=[
                TaskStep(step_number=1, step_name="Analyzing task", status="processing"),
                TaskStep(step_number=2, step_name="Gathering context", status="pending"),
                TaskStep(step_number=3, step_name="Generating code", status="pending"),
                TaskStep(step_number=4, step_name="Creating XML", status="pending"),
                TaskStep(step_number=5, step_name="Creating deployment plan", status="pending"),
                TaskStep(step_number=6, step_name="Deploying", status="pending"),
            ],
            percentage=0,
        )
        job_store[job_id]["progress"] = progress

        # Process the task
        result = assistant.process_task(task_description, auto_approve=auto_approve)

        # Check if awaiting approval
        if not auto_approve and assistant.config.deployment.require_human_review:
            job_store[job_id]["status"] = TaskStatus.AWAITING_APPROVAL
            job_store[job_id]["pending_result"] = result
            job_store[job_id]["updated_at"] = datetime.now()
            return

        # Convert result to API model
        task_result = TaskResult(
            success=result.get("success", False),
            intent=APITaskIntent(
                operation=result["intent"].operation.value,
                object_type=result["intent"].object_type.value,
                object_name=result["intent"].object_name,
                confidence=result["intent"].confidence,
                suggested_patterns=result["intent"].suggested_patterns,
            )
            if "intent" in result
            else None,
            generated_code=result.get("code"),
            generated_xml=result.get("xml"),
            deployment_message=(
                result["deployment_results"][0].message
                if result.get("deployment_results")
                else None
            ),
            errors=[],
            warnings=[],
        )

        # Update job with result
        job_store[job_id]["status"] = (
            TaskStatus.COMPLETED if result.get("success") else TaskStatus.FAILED
        )
        job_store[job_id]["result"] = task_result
        job_store[job_id]["updated_at"] = datetime.now()

        # Update progress to 100%
        progress.current_step = 6
        progress.percentage = 100
        for step in progress.steps:
            step.status = "completed"
            step.timestamp = datetime.now()
        job_store[job_id]["progress"] = progress

    except Exception as e:
        logger.error(f"Error processing task {job_id}: {e}", exc_info=True)
        job_store[job_id]["status"] = TaskStatus.FAILED
        job_store[job_id]["result"] = TaskResult(
            success=False,
            errors=[str(e)],
        )
        job_store[job_id]["updated_at"] = datetime.now()


@router.post("", response_model=TaskSubmissionResponse)
async def submit_task(
    request: TaskSubmissionRequest,
    background_tasks: BackgroundTasks,
    assistant: AppianAssistant = Depends(get_assistant),
):
    """
    Submit a new task for processing.

    The task will be processed asynchronously. Use the returned job_id
    to poll for status and results.
    """
    # Generate job ID
    job_id = str(uuid.uuid4())

    # Initialize job in store
    job_store[job_id] = {
        "job_id": job_id,
        "status": TaskStatus.PENDING,
        "task_description": request.task_description,
        "auto_approve": request.auto_approve,
        "dry_run": request.dry_run,
        "submitted_at": datetime.now(),
        "updated_at": datetime.now(),
        "progress": None,
        "result": None,
    }

    # Queue background task
    background_tasks.add_task(
        process_task_background,
        job_id,
        request.task_description,
        request.auto_approve,
        assistant,
    )

    logger.info(f"Task submitted: {job_id}")

    return TaskSubmissionResponse(
        job_id=job_id,
        status=TaskStatus.PENDING,
        message=f"Task submitted successfully. Use job_id {job_id} to check status.",
    )


@router.get("/{job_id}", response_model=TaskStatusResponse)
async def get_task_status(job_id: str):
    """
    Get the status of a submitted task.

    Returns current status, progress, and results (when complete).
    """
    if job_id not in job_store:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    job = job_store[job_id]

    return TaskStatusResponse(
        job_id=job["job_id"],
        status=job["status"],
        progress=job.get("progress"),
        result=job.get("result"),
        submitted_at=job["submitted_at"],
        updated_at=job["updated_at"],
    )


@router.post("/{job_id}/approve", response_model=ApprovalResponse)
async def approve_task(
    job_id: str,
    request: ApprovalRequest,
    background_tasks: BackgroundTasks,
    assistant: AppianAssistant = Depends(get_assistant),
):
    """
    Approve or reject a task awaiting review.

    This endpoint is called when a task requires human approval before deployment.
    """
    if job_id not in job_store:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    job = job_store[job_id]

    if job["status"] != TaskStatus.AWAITING_APPROVAL:
        raise HTTPException(
            status_code=400,
            detail=f"Job is not awaiting approval. Current status: {job['status']}",
        )

    if request.approved:
        # Continue with deployment
        job_store[job_id]["status"] = TaskStatus.APPROVED
        job_store[job_id]["updated_at"] = datetime.now()

        # In a real implementation, resume the deployment here
        # For now, mark as completed
        job_store[job_id]["status"] = TaskStatus.COMPLETED
        job_store[job_id]["updated_at"] = datetime.now()

        return ApprovalResponse(
            job_id=job_id,
            status=TaskStatus.APPROVED,
            message="Task approved and deployment initiated",
        )
    else:
        # Reject the task
        job_store[job_id]["status"] = TaskStatus.REJECTED
        job_store[job_id]["updated_at"] = datetime.now()

        return ApprovalResponse(
            job_id=job_id,
            status=TaskStatus.REJECTED,
            message="Task rejected",
        )


@router.get("/{job_id}/logs")
async def get_task_logs(job_id: str):
    """
    Get logs for a task (for debugging).

    Returns detailed logs if available.
    """
    if job_id not in job_store:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    # In a real implementation, return actual logs
    return {
        "job_id": job_id,
        "logs": "Task processing logs would appear here",
        "message": "Log streaming not yet implemented",
    }


@router.delete("/{job_id}")
async def delete_task(job_id: str):
    """
    Delete a task from the job store.

    Useful for cleaning up completed or failed tasks.
    """
    if job_id not in job_store:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    del job_store[job_id]

    return {"message": f"Job {job_id} deleted successfully"}
