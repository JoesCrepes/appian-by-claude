"""
Architecture information endpoints.
"""

from fastapi import APIRouter, Depends

from ..models import ArchitectureSummaryResponse
from ..dependencies import get_assistant
from ...assistant import AppianAssistant

router = APIRouter()


@router.get("/summary", response_model=ArchitectureSummaryResponse)
async def get_architecture_summary(assistant: AppianAssistant = Depends(get_assistant)):
    """
    Get a summary of the application architecture.

    Returns total object counts and breakdown by type.
    """
    summary = assistant.get_architecture_summary()

    return ArchitectureSummaryResponse(
        total_objects=summary["total_objects"],
        objects_by_type=summary["objects_by_type"],
        last_updated=summary.get("last_updated"),
    )


@router.get("/stats")
async def get_architecture_stats(assistant: AppianAssistant = Depends(get_assistant)):
    """
    Get detailed architecture statistics.

    Returns additional metrics beyond the basic summary.
    """
    summary = assistant.get_architecture_summary()

    # Calculate additional stats
    total_dependencies = 0
    total_dependents = 0

    for obj in assistant.architecture_index.objects.values():
        total_dependencies += len(obj.dependencies)
        total_dependents += len(obj.dependents)

    return {
        "total_objects": summary["total_objects"],
        "objects_by_type": summary["objects_by_type"],
        "total_dependencies": total_dependencies,
        "total_dependents": total_dependents,
        "average_dependencies": (
            total_dependencies / summary["total_objects"]
            if summary["total_objects"] > 0
            else 0
        ),
        "average_dependents": (
            total_dependents / summary["total_objects"]
            if summary["total_objects"] > 0
            else 0
        ),
        "last_updated": summary.get("last_updated"),
    }


@router.get("/object-types")
async def get_object_types():
    """
    Get list of supported object types.

    Returns all Appian object types that the system can generate.
    """
    from ...core.architecture_index import AppianObjectType

    return {
        "object_types": [obj_type.value for obj_type in AppianObjectType],
        "count": len(AppianObjectType),
    }


@router.get("/patterns")
async def get_available_patterns(assistant: AppianAssistant = Depends(get_assistant)):
    """
    Get list of available component patterns.

    Returns patterns from the component library that can be used for generation.
    """
    from pathlib import Path

    pattern_path = assistant.config.paths.component_library / "patterns"
    patterns = []

    if pattern_path.exists():
        for category_dir in pattern_path.iterdir():
            if category_dir.is_dir():
                category_patterns = []
                for pattern_file in category_dir.glob("*.md"):
                    category_patterns.append(
                        {"name": pattern_file.stem, "file": pattern_file.name}
                    )

                if category_patterns:
                    patterns.append({"category": category_dir.name, "patterns": category_patterns})

    return {"patterns": patterns, "total_categories": len(patterns)}
