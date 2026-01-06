"""
XML Transformation Engine

Transforms generated SAIL code and metadata into properly formatted Appian XML
using version-specific templates.
"""

from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime
import uuid as uuid_lib

from .templates import TemplateManager
from .architecture_index import AppianObjectType, AppianObject


class XMLTransformer:
    """
    Transforms code and metadata into Appian XML format.

    Uses templates to generate properly structured XML for different object types.
    """

    def __init__(self, template_manager: TemplateManager):
        self.template_manager = template_manager

    def create_xml(
        self,
        object_type: AppianObjectType,
        name: str,
        description: str,
        code: str,
        uuid: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Create XML for a new Appian object.

        Args:
            object_type: Type of Appian object
            name: Object name
            description: Object description
            code: Generated SAIL/expression code
            uuid: UUID for the object (generates new one if not provided)
            metadata: Additional metadata (rule inputs, etc.)

        Returns:
            Generated XML string

        Raises:
            ValueError: If template rendering fails
        """
        # Generate UUID if not provided
        if uuid is None:
            uuid = self._generate_uuid()

        # Build template context
        context = self._build_context(
            object_type=object_type,
            name=name,
            description=description,
            code=code,
            uuid=uuid,
            metadata=metadata or {},
        )

        # Render template
        xml = self.template_manager.render_template(object_type, context)

        return xml

    def modify_xml(
        self,
        existing_xml: str,
        object_type: AppianObjectType,
        modifications: Dict[str, Any],
    ) -> str:
        """
        Modify existing Appian object XML.

        Args:
            existing_xml: The existing XML content
            object_type: Type of Appian object
            modifications: Dictionary of fields to modify

        Returns:
            Modified XML string
        """
        from lxml import etree

        # Parse existing XML
        try:
            root = etree.fromstring(existing_xml.encode("utf-8"))
        except Exception as e:
            raise ValueError(f"Failed to parse existing XML: {e}")

        # Apply modifications based on object type
        if object_type == AppianObjectType.INTERFACE:
            root = self._modify_interface_xml(root, modifications)
        elif object_type == AppianObjectType.EXPRESSION_RULE:
            root = self._modify_expression_rule_xml(root, modifications)
        elif object_type == AppianObjectType.CONSTANT:
            root = self._modify_constant_xml(root, modifications)

        # Update modified date
        modified_date_elem = root.find(".//{*}modifiedDate")
        if modified_date_elem is not None:
            modified_date_elem.text = datetime.now().isoformat()

        # Convert back to string
        return etree.tostring(root, encoding="unicode", pretty_print=True)

    def _modify_interface_xml(self, root, modifications: Dict[str, Any]):
        """Modify interface-specific XML elements."""
        # Update definition (SAIL code) if provided
        if "sail_code" in modifications:
            definition_elem = root.find(".//{*}definition")
            if definition_elem is not None:
                definition_elem.text = f"\n{modifications['sail_code']}\n    "

        # Update description if provided
        if "description" in modifications:
            desc_elem = root.find(".//{*}description")
            if desc_elem is not None:
                desc_elem.text = modifications["description"]

        # Update rule inputs if provided
        if "rule_inputs" in modifications:
            # Remove existing rule inputs
            rule_inputs_elem = root.find(".//{*}ruleInputs")
            if rule_inputs_elem is not None:
                rule_inputs_elem.clear()

                # Add new rule inputs
                for rule_input in modifications["rule_inputs"]:
                    self._add_rule_input(rule_inputs_elem, rule_input)

        return root

    def _modify_expression_rule_xml(self, root, modifications: Dict[str, Any]):
        """Modify expression rule-specific XML elements."""
        # Update definition (expression code) if provided
        if "expression_code" in modifications:
            definition_elem = root.find(".//{*}definition")
            if definition_elem is not None:
                definition_elem.text = f"\n{modifications['expression_code']}\n    "

        # Update description if provided
        if "description" in modifications:
            desc_elem = root.find(".//{*}description")
            if desc_elem is not None:
                desc_elem.text = modifications["description"]

        return root

    def _modify_constant_xml(self, root, modifications: Dict[str, Any]):
        """Modify constant-specific XML elements."""
        # Update value if provided
        if "value" in modifications:
            value_elem = root.find(".//{*}value")
            if value_elem is not None:
                value_elem.text = f"\n{modifications['value']}\n    "

        # Update data type if provided
        if "data_type" in modifications:
            data_type_elem = root.find(".//{*}dataType")
            if data_type_elem is not None:
                data_type_elem.text = modifications["data_type"]

        return root

    def _add_rule_input(self, parent, rule_input: Dict[str, Any]):
        """Add a rule input element to the XML."""
        from lxml import etree

        ri_elem = etree.SubElement(parent, "ruleInput")

        name_elem = etree.SubElement(ri_elem, "name")
        name_elem.text = rule_input.get("name", "")

        type_elem = etree.SubElement(ri_elem, "type")
        type_elem.text = rule_input.get("type", "Any Type")

        multiple_elem = etree.SubElement(ri_elem, "multiple")
        multiple_elem.text = str(rule_input.get("multiple", False)).lower()

        required_elem = etree.SubElement(ri_elem, "required")
        required_elem.text = str(rule_input.get("required", False)).lower()

        if "description" in rule_input and rule_input["description"]:
            desc_elem = etree.SubElement(ri_elem, "description")
            desc_elem.text = rule_input["description"]

    def _build_context(
        self,
        object_type: AppianObjectType,
        name: str,
        description: str,
        code: str,
        uuid: str,
        metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Build template context dictionary."""
        context = {
            "uuid": uuid,
            "name": name,
            "description": description,
            "created_by": metadata.get("created_by", "AI Assistant"),
            "created_date": datetime.now().isoformat(),
            "modified_date": datetime.now().isoformat(),
        }

        # Add object-type-specific fields
        if object_type == AppianObjectType.INTERFACE:
            context["sail_code"] = code
            context["rule_inputs"] = metadata.get("rule_inputs", [])
        elif object_type == AppianObjectType.EXPRESSION_RULE:
            context["expression_code"] = code
            context["rule_inputs"] = metadata.get("rule_inputs", [])
        elif object_type == AppianObjectType.CONSTANT:
            context["value"] = code
            context["data_type"] = metadata.get("data_type", "Text")

        # Add optional fields
        if "parent_uuid" in metadata:
            context["parent_uuid"] = metadata["parent_uuid"]

        return context

    def _generate_uuid(self) -> str:
        """Generate a new UUID for an Appian object."""
        return str(uuid_lib.uuid4())

    def extract_metadata_from_xml(self, xml: str) -> Dict[str, Any]:
        """
        Extract metadata from existing Appian XML.

        Args:
            xml: XML content

        Returns:
            Dictionary with extracted metadata
        """
        from lxml import etree

        try:
            root = etree.fromstring(xml.encode("utf-8"))
        except Exception as e:
            raise ValueError(f"Failed to parse XML: {e}")

        metadata = {}

        # Extract common fields
        for field in ["uuid", "name", "description", "createdBy", "createdDate", "modifiedDate"]:
            elem = root.find(f".//{{{root.nsmap[None]}}}{field}")
            if elem is not None and elem.text:
                # Convert camelCase to snake_case
                field_name = "".join(
                    ["_" + c.lower() if c.isupper() else c for c in field]
                ).lstrip("_")
                metadata[field_name] = elem.text.strip()

        # Extract definition (code)
        definition_elem = root.find(f".//{{{root.nsmap[None]}}}definition")
        if definition_elem is not None and definition_elem.text:
            metadata["code"] = definition_elem.text.strip()

        return metadata
