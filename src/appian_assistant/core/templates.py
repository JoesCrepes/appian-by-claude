"""
Template System for Appian XML Generation

Manages version-specific XML templates for different Appian object types.
Uses Jinja2 for template rendering with parameterized placeholders.
"""

from pathlib import Path
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, Template
from enum import Enum
from .architecture_index import AppianObjectType


class TemplateManager:
    """
    Manages XML templates for Appian objects.

    Templates are organized by Appian version (e.g., v25.3) and object type.
    """

    def __init__(self, templates_path: Path, appian_version: str = "25.3"):
        self.templates_path = templates_path
        self.appian_version = appian_version
        self.version_path = templates_path / f"v{appian_version}"

        # Initialize Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(str(self.version_path)),
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True,
        )

        # Add custom filters
        self.env.filters["xml_escape"] = self._xml_escape

    def _xml_escape(self, text: str) -> str:
        """Escape special characters for XML."""
        if not text:
            return ""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;")
        )

    def get_template(self, object_type: AppianObjectType) -> Optional[Template]:
        """
        Get the template for a specific object type.

        Args:
            object_type: The Appian object type

        Returns:
            Jinja2 Template object or None if not found
        """
        template_filename = f"{object_type.value}.xml.j2"

        try:
            return self.env.get_template(template_filename)
        except Exception as e:
            print(f"Warning: Template not found for {object_type.value}: {e}")
            return None

    def render_template(
        self,
        object_type: AppianObjectType,
        context: Dict[str, Any],
    ) -> str:
        """
        Render a template with the given context.

        Args:
            object_type: The Appian object type
            context: Dictionary of variables to pass to the template

        Returns:
            Rendered XML string

        Raises:
            ValueError: If template is not found or rendering fails
        """
        template = self.get_template(object_type)
        if not template:
            raise ValueError(f"Template not found for object type: {object_type.value}")

        try:
            return template.render(**context)
        except Exception as e:
            raise ValueError(f"Failed to render template for {object_type.value}: {e}")

    def validate_context(
        self,
        object_type: AppianObjectType,
        context: Dict[str, Any],
    ) -> tuple[bool, list[str]]:
        """
        Validate that the context contains all required fields for the template.

        Args:
            object_type: The Appian object type
            context: Dictionary of variables

        Returns:
            Tuple of (is_valid, list_of_missing_fields)
        """
        required_fields = self._get_required_fields(object_type)
        missing_fields = [field for field in required_fields if field not in context]

        return len(missing_fields) == 0, missing_fields

    def _get_required_fields(self, object_type: AppianObjectType) -> list[str]:
        """
        Get the list of required fields for a given object type.

        Args:
            object_type: The Appian object type

        Returns:
            List of required field names
        """
        # Define required fields for each object type
        required_by_type = {
            AppianObjectType.INTERFACE: ["uuid", "name", "description", "sail_code"],
            AppianObjectType.EXPRESSION_RULE: ["uuid", "name", "description", "expression_code"],
            AppianObjectType.CONSTANT: ["uuid", "name", "description", "value", "data_type"],
            AppianObjectType.RECORD_TYPE: ["uuid", "name", "description", "source_type"],
            AppianObjectType.DATA_STORE: ["uuid", "name", "description"],
            AppianObjectType.DATA_STORE_ENTITY: ["uuid", "name", "description", "fields"],
            AppianObjectType.PROCESS_MODEL: ["uuid", "name", "description"],
            AppianObjectType.INTEGRATION: ["uuid", "name", "description", "connected_system"],
            AppianObjectType.CONNECTED_SYSTEM: ["uuid", "name", "description", "system_type"],
        }

        return required_by_type.get(object_type, ["uuid", "name", "description"])

    def list_available_templates(self) -> list[str]:
        """
        List all available templates for the current Appian version.

        Returns:
            List of template filenames
        """
        if not self.version_path.exists():
            return []

        return [
            f.stem.replace(".xml", "")
            for f in self.version_path.glob("*.xml.j2")
        ]

    def create_default_context(self, object_type: AppianObjectType) -> Dict[str, Any]:
        """
        Create a default context with placeholder values for a given object type.

        Args:
            object_type: The Appian object type

        Returns:
            Dictionary with default context values
        """
        import uuid
        from datetime import datetime

        base_context = {
            "uuid": str(uuid.uuid4()),
            "name": f"New{object_type.value.title().replace('_', '')}",
            "description": f"Generated {object_type.value.replace('_', ' ')}",
            "created_by": "AI Assistant",
            "created_date": datetime.now().isoformat(),
            "modified_date": datetime.now().isoformat(),
        }

        # Add type-specific defaults
        type_specific = {
            AppianObjectType.INTERFACE: {
                "sail_code": "a!textField(label: \"Field\", value: \"\")",
            },
            AppianObjectType.EXPRESSION_RULE: {
                "expression_code": "\"Hello World\"",
            },
            AppianObjectType.CONSTANT: {
                "value": "\"Sample Value\"",
                "data_type": "Text",
            },
            AppianObjectType.RECORD_TYPE: {
                "source_type": "database",
                "source": {},
            },
            AppianObjectType.DATA_STORE: {
                "entities": [],
            },
            AppianObjectType.DATA_STORE_ENTITY: {
                "fields": [],
            },
        }

        if object_type in type_specific:
            base_context.update(type_specific[object_type])

        return base_context
