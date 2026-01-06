"""
Architecture Index System

Manages metadata about Appian objects for efficient lookup and dependency tracking.
This minimizes token consumption by providing high-level object information without
needing to parse full XML files.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


class AppianObjectType(str, Enum):
    """Supported Appian object types."""

    INTERFACE = "interface"
    EXPRESSION_RULE = "expression_rule"
    CONSTANT = "constant"
    RECORD_TYPE = "record_type"
    DATA_STORE = "data_store"
    DATA_STORE_ENTITY = "data_store_entity"
    CDT = "cdt"
    PROCESS_MODEL = "process_model"
    INTEGRATION = "integration"
    CONNECTED_SYSTEM = "connected_system"
    SITE = "site"
    REPORT = "report"
    DECISION_RULE = "decision_rule"
    GROUP = "group"
    FOLDER = "folder"
    DOCUMENT_TEMPLATE = "document_template"


class AppianObject(BaseModel):
    """Metadata for a single Appian object."""

    uuid: str
    name: str
    object_type: AppianObjectType
    description: Optional[str] = None
    attributes: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)  # List of UUIDs
    dependents: List[str] = Field(default_factory=list)  # Objects that depend on this
    last_modified: datetime = Field(default_factory=datetime.now)
    file_path: Optional[str] = None
    tags: List[str] = Field(default_factory=list)

    def to_summary(self) -> str:
        """Generate a human-readable summary of this object."""
        summary_parts = [
            f"Name: {self.name}",
            f"Type: {self.object_type.value}",
            f"UUID: {self.uuid}",
        ]

        if self.description:
            summary_parts.append(f"Description: {self.description}")

        if self.attributes:
            attr_str = ", ".join(f"{k}: {v}" for k, v in self.attributes.items())
            summary_parts.append(f"Attributes: {attr_str}")

        if self.dependencies:
            summary_parts.append(f"Dependencies: {len(self.dependencies)} objects")

        return " | ".join(summary_parts)


class ArchitectureIndex:
    """
    Manages the architecture index for the Appian application.

    The index provides fast lookup of objects and their relationships without
    needing to parse full XML files.
    """

    def __init__(self, index_path: Path):
        self.index_path = index_path
        self.objects: Dict[str, AppianObject] = {}
        self.name_to_uuid: Dict[str, str] = {}
        self.load()

    def load(self):
        """Load the architecture index from disk."""
        if self.index_path.exists():
            with open(self.index_path, "r") as f:
                data = json.load(f)
                self.objects = {
                    uuid: AppianObject(**obj_data)
                    for uuid, obj_data in data.get("objects", {}).items()
                }
                self._rebuild_name_index()
        else:
            self.objects = {}
            self.name_to_uuid = {}

    def save(self):
        """Save the architecture index to disk."""
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "objects": {uuid: obj.model_dump(mode="json") for uuid, obj in self.objects.items()},
            "last_updated": datetime.now().isoformat(),
        }
        with open(self.index_path, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def _rebuild_name_index(self):
        """Rebuild the name-to-UUID lookup index."""
        self.name_to_uuid = {obj.name: uuid for uuid, obj in self.objects.items()}

    def add_object(self, obj: AppianObject) -> None:
        """Add or update an object in the index."""
        self.objects[obj.uuid] = obj
        self.name_to_uuid[obj.name] = obj.uuid

        # Update dependents
        for dep_uuid in obj.dependencies:
            if dep_uuid in self.objects:
                if obj.uuid not in self.objects[dep_uuid].dependents:
                    self.objects[dep_uuid].dependents.append(obj.uuid)

    def get_object(self, identifier: str) -> Optional[AppianObject]:
        """
        Get an object by UUID or name.

        Args:
            identifier: Either a UUID or object name

        Returns:
            AppianObject if found, None otherwise
        """
        # Try UUID first
        if identifier in self.objects:
            return self.objects[identifier]

        # Try name lookup
        if identifier in self.name_to_uuid:
            return self.objects[self.name_to_uuid[identifier]]

        return None

    def find_objects(
        self,
        object_type: Optional[AppianObjectType] = None,
        name_pattern: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> List[AppianObject]:
        """
        Find objects matching the given criteria.

        Args:
            object_type: Filter by object type
            name_pattern: Filter by name (case-insensitive substring match)
            tags: Filter by tags (object must have all specified tags)

        Returns:
            List of matching AppianObject instances
        """
        results = []

        for obj in self.objects.values():
            # Type filter
            if object_type and obj.object_type != object_type:
                continue

            # Name filter
            if name_pattern and name_pattern.lower() not in obj.name.lower():
                continue

            # Tags filter
            if tags and not all(tag in obj.tags for tag in tags):
                continue

            results.append(obj)

        return results

    def get_dependencies(self, uuid: str, recursive: bool = False) -> List[AppianObject]:
        """
        Get all dependencies for an object.

        Args:
            uuid: UUID of the object
            recursive: If True, get all transitive dependencies

        Returns:
            List of dependent AppianObject instances
        """
        obj = self.objects.get(uuid)
        if not obj:
            return []

        if not recursive:
            return [self.objects[dep_uuid] for dep_uuid in obj.dependencies if dep_uuid in self.objects]

        # Recursive dependency resolution
        visited = set()
        to_visit = [uuid]
        dependencies = []

        while to_visit:
            current_uuid = to_visit.pop()
            if current_uuid in visited:
                continue

            visited.add(current_uuid)
            current_obj = self.objects.get(current_uuid)
            if not current_obj:
                continue

            for dep_uuid in current_obj.dependencies:
                if dep_uuid not in visited and dep_uuid in self.objects:
                    dependencies.append(self.objects[dep_uuid])
                    to_visit.append(dep_uuid)

        return dependencies

    def get_dependents(self, uuid: str, recursive: bool = False) -> List[AppianObject]:
        """
        Get all objects that depend on this object.

        Args:
            uuid: UUID of the object
            recursive: If True, get all transitive dependents

        Returns:
            List of dependent AppianObject instances
        """
        obj = self.objects.get(uuid)
        if not obj:
            return []

        if not recursive:
            return [self.objects[dep_uuid] for dep_uuid in obj.dependents if dep_uuid in self.objects]

        # Recursive dependent resolution
        visited = set()
        to_visit = [uuid]
        dependents = []

        while to_visit:
            current_uuid = to_visit.pop()
            if current_uuid in visited:
                continue

            visited.add(current_uuid)
            current_obj = self.objects.get(current_uuid)
            if not current_obj:
                continue

            for dep_uuid in current_obj.dependents:
                if dep_uuid not in visited and dep_uuid in self.objects:
                    dependents.append(self.objects[dep_uuid])
                    to_visit.append(dep_uuid)

        return dependents

    def get_impact_analysis(self, uuid: str) -> Dict[str, Any]:
        """
        Get an impact analysis showing what would be affected by changes to this object.

        Args:
            uuid: UUID of the object

        Returns:
            Dictionary with impact analysis information
        """
        obj = self.objects.get(uuid)
        if not obj:
            return {"error": "Object not found"}

        direct_dependents = self.get_dependents(uuid, recursive=False)
        all_dependents = self.get_dependents(uuid, recursive=True)

        return {
            "object": obj.to_summary(),
            "direct_dependents": len(direct_dependents),
            "total_affected": len(all_dependents),
            "affected_by_type": self._count_by_type(all_dependents),
            "critical_paths": self._find_critical_paths(uuid),
        }

    def _count_by_type(self, objects: List[AppianObject]) -> Dict[str, int]:
        """Count objects by type."""
        counts = {}
        for obj in objects:
            type_name = obj.object_type.value
            counts[type_name] = counts.get(type_name, 0) + 1
        return counts

    def _find_critical_paths(self, uuid: str, max_paths: int = 5) -> List[List[str]]:
        """
        Find critical dependency paths (longest chains of dependencies).

        Args:
            uuid: Starting UUID
            max_paths: Maximum number of paths to return

        Returns:
            List of paths (each path is a list of object names)
        """
        paths = []

        def dfs(current_uuid: str, path: List[str], visited: set):
            if len(paths) >= max_paths:
                return

            current_obj = self.objects.get(current_uuid)
            if not current_obj:
                return

            path = path + [current_obj.name]

            if not current_obj.dependents:
                paths.append(path)
                return

            for dep_uuid in current_obj.dependents:
                if dep_uuid not in visited:
                    dfs(dep_uuid, path, visited | {dep_uuid})

        dfs(uuid, [], {uuid})

        # Sort by length (longest first) and return top N
        paths.sort(key=len, reverse=True)
        return paths[:max_paths]

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the architecture index."""
        type_counts = self._count_by_type(list(self.objects.values()))

        return {
            "total_objects": len(self.objects),
            "objects_by_type": type_counts,
            "last_updated": max(
                (obj.last_modified for obj in self.objects.values()),
                default=datetime.now(),
            ).isoformat(),
        }
