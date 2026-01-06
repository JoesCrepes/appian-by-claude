"""
Pydantic models for API requests and responses.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class TaskStatus(str, Enum):
    """Status of a task/job."""

    PENDING = "pending"
    PROCESSING = "processing"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskSubmissionRequest(BaseModel):
    """Request model for task submission."""

    task_description: str = Field(..., min_length=10, description="Natural language task description")
    auto_approve: bool = Field(default=False, description="Skip human review if true")
    dry_run: bool = Field(default=True, description="Run in dry-run mode")


class TaskSubmissionResponse(BaseModel):
    """Response model for task submission."""

    job_id: str = Field(..., description="Unique job identifier")
    status: TaskStatus = Field(..., description="Initial job status")
    message: str = Field(..., description="Submission confirmation message")


class TaskStep(BaseModel):
    """Individual step in task processing."""

    step_number: int
    step_name: str
    status: str  # pending, processing, completed, failed
    message: Optional[str] = None
    timestamp: Optional[datetime] = None


class TaskProgress(BaseModel):
    """Progress information for a task."""

    current_step: int
    total_steps: int
    steps: List[TaskStep]
    percentage: int


class TaskIntent(BaseModel):
    """Parsed task intent."""

    operation: str
    object_type: str
    object_name: Optional[str]
    confidence: float
    suggested_patterns: List[str]


class TaskResult(BaseModel):
    """Complete task result."""

    success: bool
    intent: Optional[TaskIntent] = None
    generated_code: Optional[str] = None
    generated_xml: Optional[str] = None
    deployment_message: Optional[str] = None
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class TaskStatusResponse(BaseModel):
    """Response model for task status."""

    job_id: str
    status: TaskStatus
    progress: Optional[TaskProgress] = None
    result: Optional[TaskResult] = None
    submitted_at: datetime
    updated_at: datetime


class ApprovalRequest(BaseModel):
    """Request model for approval/rejection."""

    approved: bool = Field(..., description="True to approve, False to reject")
    comment: Optional[str] = Field(None, description="Optional comment")


class ApprovalResponse(BaseModel):
    """Response model for approval action."""

    job_id: str
    status: TaskStatus
    message: str


class AppianObjectSummary(BaseModel):
    """Summary of an Appian object."""

    uuid: str
    name: str
    object_type: str
    description: Optional[str] = None
    last_modified: datetime
    dependencies_count: int = 0
    dependents_count: int = 0


class ObjectListResponse(BaseModel):
    """Response model for object listing."""

    objects: List[AppianObjectSummary]
    total: int
    object_type: Optional[str] = None


class ObjectDetailResponse(BaseModel):
    """Detailed information about an object."""

    uuid: str
    name: str
    object_type: str
    description: Optional[str] = None
    attributes: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)
    dependents: List[str] = Field(default_factory=list)
    last_modified: datetime
    tags: List[str] = Field(default_factory=list)


class ImpactAnalysisResponse(BaseModel):
    """Impact analysis for an object."""

    object_name: str
    direct_dependents: int
    total_affected: int
    affected_by_type: Dict[str, int]
    critical_paths: List[List[str]]


class ArchitectureSummaryResponse(BaseModel):
    """Architecture summary statistics."""

    total_objects: int
    objects_by_type: Dict[str, int]
    last_updated: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    status_code: int
    details: Optional[str] = None
