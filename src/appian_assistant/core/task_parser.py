"""
Task Parser and Analyzer

Parses natural language task descriptions and determines:
- What type of operation is needed (create/modify/configure)
- Which Appian objects are affected
- What changes are required
- Which component patterns might be relevant
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum
from .architecture_index import AppianObjectType


class TaskOperation(str, Enum):
    """Types of operations that can be performed."""

    CREATE = "create"
    MODIFY = "modify"
    CONFIGURE = "configure"
    DELETE = "delete"  # Not supported in initial release


class TaskIntent(BaseModel):
    """Parsed intent from a natural language task."""

    operation: TaskOperation
    object_type: AppianObjectType
    object_name: Optional[str] = None
    object_uuid: Optional[str] = None
    description: str
    requirements: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str] = Field(default_factory=list)
    affected_objects: List[str] = Field(default_factory=list)
    suggested_patterns: List[str] = Field(default_factory=list)
    confidence: float = 0.0


class TaskParser:
    """
    Parses and analyzes natural language task descriptions.

    This class uses keyword matching and pattern recognition to understand
    what the user wants to accomplish. In a full implementation, this would
    integrate with an LLM for more sophisticated understanding.
    """

    # Keywords that indicate different operations
    CREATE_KEYWORDS = ["create", "add", "new", "build", "generate", "make"]
    MODIFY_KEYWORDS = ["modify", "update", "change", "edit", "alter", "adjust", "fix"]
    CONFIGURE_KEYWORDS = ["configure", "set", "setup", "adjust settings"]

    # Keywords for different object types
    OBJECT_TYPE_KEYWORDS = {
        AppianObjectType.INTERFACE: [
            "interface",
            "form",
            "view",
            "screen",
            "ui",
            "page",
            "dashboard",
        ],
        AppianObjectType.EXPRESSION_RULE: [
            "expression rule",
            "rule",
            "function",
            "expression",
            "calculation",
        ],
        AppianObjectType.CONSTANT: ["constant", "const", "configuration value"],
        AppianObjectType.RECORD_TYPE: ["record", "record type", "entity"],
        AppianObjectType.DATA_STORE: ["data store", "database"],
        AppianObjectType.PROCESS_MODEL: ["process", "workflow", "process model"],
        AppianObjectType.INTEGRATION: ["integration", "api call", "web service"],
    }

    # UI component patterns keywords
    PATTERN_KEYWORDS = {
        "kpi-dashboard": ["kpi", "dashboard", "metrics", "key performance"],
        "multi-step-form": ["multi-step", "wizard", "step by step", "multi page"],
        "master-detail": ["master detail", "list and detail", "grid with detail"],
        "card-grid": ["card grid", "cards", "card layout"],
        "search-filter": ["search", "filter", "find"],
        "data-grid": ["grid", "table", "list"],
    }

    def parse(self, task_description: str) -> TaskIntent:
        """
        Parse a natural language task description.

        Args:
            task_description: The task to parse

        Returns:
            TaskIntent with parsed information
        """
        task_lower = task_description.lower()

        # Determine operation
        operation = self._detect_operation(task_lower)

        # Determine object type
        object_type = self._detect_object_type(task_lower)

        # Extract object name if mentioned
        object_name = self._extract_object_name(task_description, object_type)

        # Extract requirements and criteria
        requirements = self._extract_requirements(task_description)
        acceptance_criteria = self._extract_acceptance_criteria(task_description)

        # Suggest relevant patterns
        suggested_patterns = self._suggest_patterns(task_lower, object_type)

        # Calculate confidence based on clarity of detection
        confidence = self._calculate_confidence(operation, object_type, object_name)

        return TaskIntent(
            operation=operation,
            object_type=object_type,
            object_name=object_name,
            description=task_description,
            requirements=requirements,
            acceptance_criteria=acceptance_criteria,
            suggested_patterns=suggested_patterns,
            confidence=confidence,
        )

    def _detect_operation(self, task_lower: str) -> TaskOperation:
        """Detect what operation is being requested."""
        for keyword in self.CREATE_KEYWORDS:
            if keyword in task_lower:
                return TaskOperation.CREATE

        for keyword in self.MODIFY_KEYWORDS:
            if keyword in task_lower:
                return TaskOperation.MODIFY

        for keyword in self.CONFIGURE_KEYWORDS:
            if keyword in task_lower:
                return TaskOperation.CONFIGURE

        # Default to CREATE if unclear
        return TaskOperation.CREATE

    def _detect_object_type(self, task_lower: str) -> AppianObjectType:
        """Detect what type of Appian object is being referenced."""
        # Check each object type's keywords
        matches = []
        for obj_type, keywords in self.OBJECT_TYPE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in task_lower:
                    matches.append((obj_type, len(keyword)))

        # Return the match with the longest keyword (most specific)
        if matches:
            matches.sort(key=lambda x: x[1], reverse=True)
            return matches[0][0]

        # Default to interface if unclear
        return AppianObjectType.INTERFACE

    def _extract_object_name(
        self, task_description: str, object_type: AppianObjectType
    ) -> Optional[str]:
        """
        Extract the object name from the task description.

        Looks for patterns like:
        - "interface named 'X'"
        - "the 'X' interface"
        - "X interface"
        """
        import re

        # Try quoted names first
        quoted_match = re.search(r"['\"]([^'\"]+)['\"]", task_description)
        if quoted_match:
            return quoted_match.group(1)

        # Try "named X" or "called X" patterns
        named_match = re.search(
            r"(?:named|called)\s+(\w+(?:\s+\w+)*)", task_description, re.IGNORECASE
        )
        if named_match:
            return named_match.group(1).strip()

        return None

    def _extract_requirements(self, task_description: str) -> List[str]:
        """
        Extract explicit requirements from the task description.

        Looks for bulleted lists, numbered lists, or sentences with "should", "must", etc.
        """
        requirements = []
        lines = task_description.split("\n")

        for line in lines:
            line = line.strip()

            # Check for bulleted/numbered lists
            if line.startswith(("-", "*", "•")) or (
                len(line) > 0 and line[0].isdigit() and line[1] in (".", ")")
            ):
                requirement = line.lstrip("-*•0123456789.) ").strip()
                if requirement:
                    requirements.append(requirement)

            # Check for requirement keywords
            elif any(
                keyword in line.lower()
                for keyword in ["should", "must", "need to", "required to"]
            ):
                requirements.append(line)

        return requirements

    def _extract_acceptance_criteria(self, task_description: str) -> List[str]:
        """
        Extract acceptance criteria from the task description.

        Looks for sections marked as "Acceptance Criteria" or similar.
        """
        criteria = []
        lines = task_description.split("\n")
        in_criteria_section = False

        for line in lines:
            line_lower = line.lower()

            # Check if we're entering acceptance criteria section
            if "acceptance criteria" in line_lower or "definition of done" in line_lower:
                in_criteria_section = True
                continue

            # Check if we're leaving the section (new header or blank line after content)
            if in_criteria_section and line.strip() and line.startswith("#"):
                in_criteria_section = False

            # Collect criteria items
            if in_criteria_section:
                line = line.strip()
                if line.startswith(("-", "*", "•")) or (
                    len(line) > 0 and line[0].isdigit() and line[1] in (".", ")")
                ):
                    criterion = line.lstrip("-*•0123456789.) ").strip()
                    if criterion:
                        criteria.append(criterion)

        return criteria

    def _suggest_patterns(
        self, task_lower: str, object_type: AppianObjectType
    ) -> List[str]:
        """Suggest relevant component patterns based on task description."""
        if object_type != AppianObjectType.INTERFACE:
            return []

        suggested = []
        for pattern_name, keywords in self.PATTERN_KEYWORDS.items():
            for keyword in keywords:
                if keyword in task_lower:
                    if pattern_name not in suggested:
                        suggested.append(pattern_name)

        return suggested

    def _calculate_confidence(
        self,
        operation: TaskOperation,
        object_type: AppianObjectType,
        object_name: Optional[str],
    ) -> float:
        """
        Calculate confidence score for the parsed intent.

        Returns a value between 0 and 1.
        """
        confidence = 0.5  # Base confidence

        # Higher confidence if we detected an object name
        if object_name:
            confidence += 0.3

        # Confidence is high for interface operations (our strongest detection)
        if object_type == AppianObjectType.INTERFACE:
            confidence += 0.2

        return min(confidence, 1.0)


class TaskAnalyzer:
    """
    Analyzes parsed tasks to determine dependencies and planning information.
    """

    def __init__(self, architecture_index):
        self.architecture_index = architecture_index

    def analyze(self, intent: TaskIntent) -> Dict[str, Any]:
        """
        Analyze a parsed task intent to gather additional context.

        Args:
            intent: The parsed task intent

        Returns:
            Dictionary with analysis results
        """
        analysis = {
            "intent": intent,
            "existing_object": None,
            "dependencies": [],
            "impacted_objects": [],
            "recommended_approach": "",
        }

        # Check if object already exists
        if intent.object_name:
            existing = self.architecture_index.get_object(intent.object_name)
            if existing:
                analysis["existing_object"] = existing
                analysis["dependencies"] = self.architecture_index.get_dependencies(
                    existing.uuid
                )
                analysis["impacted_objects"] = self.architecture_index.get_dependents(
                    existing.uuid
                )

        # Determine recommended approach
        if intent.operation == TaskOperation.CREATE:
            if analysis["existing_object"]:
                analysis[
                    "recommended_approach"
                ] = f"Object '{intent.object_name}' already exists. Consider modifying it instead."
            else:
                analysis[
                    "recommended_approach"
                ] = f"Create new {intent.object_type.value} object."
        elif intent.operation == TaskOperation.MODIFY:
            if not analysis["existing_object"]:
                analysis[
                    "recommended_approach"
                ] = f"Object '{intent.object_name}' not found. Consider creating it first."
            else:
                analysis[
                    "recommended_approach"
                ] = f"Modify existing {intent.object_type.value} object."

        return analysis
