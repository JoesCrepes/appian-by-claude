"""
Object management endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List

from ..models import (
    AppianObjectSummary,
    ObjectListResponse,
    ObjectDetailResponse,
    ImpactAnalysisResponse,
)
from ..dependencies import get_assistant
from ...assistant import AppianAssistant

router = APIRouter()


@router.get("", response_model=ObjectListResponse)
async def list_objects(
    object_type: Optional[str] = Query(None, description="Filter by object type"),
    assistant: AppianAssistant = Depends(get_assistant),
):
    """
    List all objects in the architecture index.

    Optionally filter by object type (interface, expression_rule, constant, etc.).
    """
    objects = assistant.list_objects(object_type=object_type)

    # Convert to response model
    summaries = []
    for obj in objects:
        # Get full object for counts
        full_obj = assistant.architecture_index.get_object(obj["uuid"])
        if full_obj:
            summaries.append(
                AppianObjectSummary(
                    uuid=full_obj.uuid,
                    name=full_obj.name,
                    object_type=full_obj.object_type.value,
                    description=full_obj.description,
                    last_modified=full_obj.last_modified,
                    dependencies_count=len(full_obj.dependencies),
                    dependents_count=len(full_obj.dependents),
                )
            )

    return ObjectListResponse(objects=summaries, total=len(summaries), object_type=object_type)


@router.get("/{identifier}", response_model=ObjectDetailResponse)
async def get_object_detail(identifier: str, assistant: AppianAssistant = Depends(get_assistant)):
    """
    Get detailed information about a specific object.

    The identifier can be either a UUID or object name.
    """
    obj = assistant.architecture_index.get_object(identifier)

    if not obj:
        raise HTTPException(status_code=404, detail=f"Object '{identifier}' not found")

    return ObjectDetailResponse(
        uuid=obj.uuid,
        name=obj.name,
        object_type=obj.object_type.value,
        description=obj.description,
        attributes=obj.attributes,
        dependencies=obj.dependencies,
        dependents=obj.dependents,
        last_modified=obj.last_modified,
        tags=obj.tags,
    )


@router.get("/{identifier}/impact", response_model=ImpactAnalysisResponse)
async def get_impact_analysis(
    identifier: str, assistant: AppianAssistant = Depends(get_assistant)
):
    """
    Get impact analysis for an object.

    Shows what would be affected if this object were modified or deleted.
    """
    obj = assistant.architecture_index.get_object(identifier)

    if not obj:
        raise HTTPException(status_code=404, detail=f"Object '{identifier}' not found")

    impact = assistant.architecture_index.get_impact_analysis(obj.uuid)

    return ImpactAnalysisResponse(
        object_name=obj.name,
        direct_dependents=impact["direct_dependents"],
        total_affected=impact["total_affected"],
        affected_by_type=impact["affected_by_type"],
        critical_paths=impact["critical_paths"],
    )


@router.get("/{identifier}/dependencies")
async def get_object_dependencies(
    identifier: str,
    recursive: bool = Query(False, description="Get all transitive dependencies"),
    assistant: AppianAssistant = Depends(get_assistant),
):
    """
    Get dependencies for an object.

    Returns the list of objects that this object depends on.
    """
    obj = assistant.architecture_index.get_object(identifier)

    if not obj:
        raise HTTPException(status_code=404, detail=f"Object '{identifier}' not found")

    dependencies = assistant.architecture_index.get_dependencies(obj.uuid, recursive=recursive)

    return {
        "object_uuid": obj.uuid,
        "object_name": obj.name,
        "recursive": recursive,
        "dependencies": [
            {"uuid": dep.uuid, "name": dep.name, "type": dep.object_type.value}
            for dep in dependencies
        ],
        "count": len(dependencies),
    }


@router.get("/{identifier}/dependents")
async def get_object_dependents(
    identifier: str,
    recursive: bool = Query(False, description="Get all transitive dependents"),
    assistant: AppianAssistant = Depends(get_assistant),
):
    """
    Get dependents for an object.

    Returns the list of objects that depend on this object.
    """
    obj = assistant.architecture_index.get_object(identifier)

    if not obj:
        raise HTTPException(status_code=404, detail=f"Object '{identifier}' not found")

    dependents = assistant.architecture_index.get_dependents(obj.uuid, recursive=recursive)

    return {
        "object_uuid": obj.uuid,
        "object_name": obj.name,
        "recursive": recursive,
        "dependents": [
            {"uuid": dep.uuid, "name": dep.name, "type": dep.object_type.value}
            for dep in dependents
        ],
        "count": len(dependents),
    }
