"""
UUID Management System

Manages UUID generation and tracking for Appian objects to ensure:
- No UUID collisions
- Referential integrity
- Proper dependency tracking
"""

import uuid
from typing import Set, Dict, Optional
from pathlib import Path
import json


class UUIDManager:
    """
    Manages UUIDs for Appian objects.

    Tracks all UUIDs in use to prevent collisions and maintains
    a registry of UUID assignments.
    """

    def __init__(self, registry_path: Optional[Path] = None):
        """
        Initialize UUID manager.

        Args:
            registry_path: Path to save UUID registry (optional)
        """
        self.registry_path = registry_path
        self.uuid_registry: Dict[str, Dict[str, str]] = {}  # uuid -> object_info
        self.name_to_uuid: Dict[str, str] = {}  # name -> uuid

        if registry_path and registry_path.exists():
            self.load_registry()

    def generate_uuid(self, object_name: str, object_type: str) -> str:
        """
        Generate a new UUID for an object.

        Args:
            object_name: Name of the object
            object_type: Type of the object

        Returns:
            Generated UUID string

        Raises:
            ValueError: If object name already has a UUID assigned
        """
        # Check if object already has a UUID
        if object_name in self.name_to_uuid:
            existing_uuid = self.name_to_uuid[object_name]
            raise ValueError(
                f"Object '{object_name}' already has UUID: {existing_uuid}. "
                "Use get_uuid() to retrieve it or unregister() to create a new one."
            )

        # Generate new UUID
        new_uuid = str(uuid.uuid4())

        # Ensure no collision (extremely unlikely but good practice)
        while new_uuid in self.uuid_registry:
            new_uuid = str(uuid.uuid4())

        # Register the UUID
        self.register_uuid(new_uuid, object_name, object_type)

        return new_uuid

    def register_uuid(self, uuid_str: str, object_name: str, object_type: str):
        """
        Register a UUID for an existing object.

        Args:
            uuid_str: The UUID to register
            object_name: Name of the object
            object_type: Type of the object

        Raises:
            ValueError: If UUID is already registered to a different object
        """
        # Check if UUID already exists
        if uuid_str in self.uuid_registry:
            existing = self.uuid_registry[uuid_str]
            if existing["name"] != object_name:
                raise ValueError(
                    f"UUID {uuid_str} is already registered to '{existing['name']}' ({existing['type']})"
                )

        # Register the UUID
        self.uuid_registry[uuid_str] = {
            "name": object_name,
            "type": object_type,
        }
        self.name_to_uuid[object_name] = uuid_str

        # Save to disk if path is configured
        if self.registry_path:
            self.save_registry()

    def get_uuid(self, object_name: str) -> Optional[str]:
        """
        Get the UUID for an object by name.

        Args:
            object_name: Name of the object

        Returns:
            UUID string if found, None otherwise
        """
        return self.name_to_uuid.get(object_name)

    def get_object_info(self, uuid_str: str) -> Optional[Dict[str, str]]:
        """
        Get object information by UUID.

        Args:
            uuid_str: The UUID to look up

        Returns:
            Dictionary with object info if found, None otherwise
        """
        return self.uuid_registry.get(uuid_str)

    def unregister_uuid(self, uuid_str: str):
        """
        Unregister a UUID.

        Args:
            uuid_str: The UUID to unregister
        """
        if uuid_str in self.uuid_registry:
            object_name = self.uuid_registry[uuid_str]["name"]
            del self.uuid_registry[uuid_str]
            if object_name in self.name_to_uuid:
                del self.name_to_uuid[object_name]

            if self.registry_path:
                self.save_registry()

    def is_uuid_available(self, uuid_str: str) -> bool:
        """
        Check if a UUID is available (not already registered).

        Args:
            uuid_str: The UUID to check

        Returns:
            True if available, False otherwise
        """
        return uuid_str not in self.uuid_registry

    def validate_uuid(self, uuid_str: str) -> bool:
        """
        Validate that a string is a properly formatted UUID.

        Args:
            uuid_str: String to validate

        Returns:
            True if valid UUID format, False otherwise
        """
        try:
            uuid.UUID(uuid_str)
            return True
        except (ValueError, AttributeError):
            return False

    def get_all_uuids(self) -> Set[str]:
        """
        Get all registered UUIDs.

        Returns:
            Set of UUID strings
        """
        return set(self.uuid_registry.keys())

    def save_registry(self):
        """Save UUID registry to disk."""
        if not self.registry_path:
            return

        self.registry_path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "registry": self.uuid_registry,
            "name_index": self.name_to_uuid,
        }

        with open(self.registry_path, "w") as f:
            json.dump(data, f, indent=2)

    def load_registry(self):
        """Load UUID registry from disk."""
        if not self.registry_path or not self.registry_path.exists():
            return

        with open(self.registry_path, "r") as f:
            data = json.load(f)

        self.uuid_registry = data.get("registry", {})
        self.name_to_uuid = data.get("name_index", {})

    def get_statistics(self) -> Dict[str, any]:
        """
        Get statistics about UUID usage.

        Returns:
            Dictionary with statistics
        """
        type_counts = {}
        for info in self.uuid_registry.values():
            obj_type = info["type"]
            type_counts[obj_type] = type_counts.get(obj_type, 0) + 1

        return {
            "total_uuids": len(self.uuid_registry),
            "by_type": type_counts,
        }
