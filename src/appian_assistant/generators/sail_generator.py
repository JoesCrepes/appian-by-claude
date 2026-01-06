"""
SAIL Code Generator

Generates SAIL code for Appian interfaces using LLM and component patterns.
"""

from typing import Dict, List, Optional, Any
from pathlib import Path
from .llm_client import LLMClient


class SAILGenerator:
    """
    Generates SAIL code for Appian interfaces.

    Uses component patterns from the library and LLM to generate
    consistent, well-structured SAIL code.
    """

    def __init__(self, llm_client: LLMClient, component_library_path: Path):
        self.llm_client = llm_client
        self.component_library_path = component_library_path

    def generate(
        self,
        requirements: str,
        suggested_patterns: List[str] = None,
        existing_code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate SAIL code based on requirements.

        Args:
            requirements: Natural language description of what to build
            suggested_patterns: List of pattern names to reference
            existing_code: Existing SAIL code to modify (for updates)
            context: Additional context (related objects, dependencies, etc.)

        Returns:
            Generated SAIL code
        """
        # Load relevant component patterns
        pattern_docs = self._load_patterns(suggested_patterns or [])

        # Build the prompt
        prompt = self._build_prompt(
            requirements=requirements,
            patterns=pattern_docs,
            existing_code=existing_code,
            context=context,
        )

        # Generate code using LLM
        system_prompt = self._get_system_prompt()
        generated_code = self.llm_client.generate(
            prompt=prompt, system_prompt=system_prompt, temperature=0.3
        )

        # Clean up the generated code
        cleaned_code = self._clean_generated_code(generated_code)

        return cleaned_code

    def _load_patterns(self, pattern_names: List[str]) -> Dict[str, str]:
        """Load component pattern documentation from markdown files."""
        patterns = {}

        for pattern_name in pattern_names:
            # Try different possible locations
            possible_paths = [
                self.component_library_path / "patterns" / "dashboards" / f"{pattern_name}.md",
                self.component_library_path / "patterns" / "forms" / f"{pattern_name}.md",
                self.component_library_path / "patterns" / "layouts" / f"{pattern_name}.md",
                self.component_library_path / "patterns" / "data-display" / f"{pattern_name}.md",
                self.component_library_path / "patterns" / "interactions" / f"{pattern_name}.md",
            ]

            for path in possible_paths:
                if path.exists():
                    with open(path, "r", encoding="utf-8") as f:
                        patterns[pattern_name] = f.read()
                    break

        return patterns

    def _get_system_prompt(self) -> str:
        """Get the system prompt for SAIL generation."""
        return """You are an expert Appian SAIL developer. Your task is to generate high-quality,
production-ready SAIL code for Appian interfaces.

Key principles:
1. Follow Appian best practices and component usage guidelines
2. Use component patterns from the library when applicable
3. Write clean, readable, well-structured code
4. Include appropriate validation and error handling
5. Use meaningful variable names and add comments where helpful
6. Respect Appian's component limitations and constraints
7. Follow responsive design principles

When generating code:
- Start with a!formLayout() for forms or appropriate top-level component
- Use proper indentation (2 spaces)
- Include required fields validation
- Use appropriate SAIL functions (a!textField, a!dropdownField, etc.)
- Consider user experience and accessibility
- Add helpful labels, placeholders, and help text

Output only the SAIL code, without any explanations or markdown formatting."""

    def _build_prompt(
        self,
        requirements: str,
        patterns: Dict[str, str],
        existing_code: Optional[str],
        context: Optional[Dict[str, Any]],
    ) -> str:
        """Build the full prompt for code generation."""
        parts = []

        # Add requirements
        parts.append("## Requirements")
        parts.append(requirements)
        parts.append("")

        # Add component patterns if available
        if patterns:
            parts.append("## Component Patterns to Follow")
            for pattern_name, pattern_doc in patterns.items():
                parts.append(f"\n### Pattern: {pattern_name}")
                parts.append(pattern_doc)
            parts.append("")

        # Add existing code if modifying
        if existing_code:
            parts.append("## Existing Code to Modify")
            parts.append("```")
            parts.append(existing_code)
            parts.append("```")
            parts.append("")
            parts.append("Modify the existing code according to the requirements above.")
        else:
            parts.append("Generate new SAIL code according to the requirements above.")

        # Add context if available
        if context:
            parts.append("\n## Additional Context")
            if "rule_inputs" in context:
                parts.append(f"Rule Inputs: {context['rule_inputs']}")
            if "related_objects" in context:
                parts.append(f"Related Objects: {context['related_objects']}")
            if "dependencies" in context:
                parts.append(f"Dependencies: {context['dependencies']}")

        return "\n".join(parts)

    def _clean_generated_code(self, code: str) -> str:
        """
        Clean up generated code by removing markdown formatting, etc.
        """
        # Remove markdown code blocks
        if code.startswith("```"):
            lines = code.split("\n")
            # Remove first and last lines if they're markdown delimiters
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            code = "\n".join(lines)

        # Trim whitespace
        code = code.strip()

        return code

    def validate_sail_syntax(self, code: str) -> tuple[bool, List[str]]:
        """
        Perform basic SAIL syntax validation.

        Args:
            code: SAIL code to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Check for balanced parentheses
        paren_count = 0
        for char in code:
            if char == "(":
                paren_count += 1
            elif char == ")":
                paren_count -= 1
            if paren_count < 0:
                errors.append("Unbalanced parentheses: too many closing parentheses")
                break

        if paren_count > 0:
            errors.append("Unbalanced parentheses: missing closing parentheses")

        # Check for common SAIL functions
        if not any(
            func in code
            for func in ["a!formLayout", "a!sectionLayout", "a!columnsLayout"]
        ):
            errors.append(
                "Warning: No layout components found. SAIL code should typically start with a layout component."
            )

        # Check for proper structure
        if "a!formLayout" in code and "contents:" not in code:
            errors.append(
                "a!formLayout found but 'contents:' parameter is missing"
            )

        return len(errors) == 0, errors


class ExpressionRuleGenerator:
    """Generates expression rule code."""

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    def generate(
        self,
        requirements: str,
        rule_inputs: Optional[List[Dict[str, Any]]] = None,
        existing_code: Optional[str] = None,
    ) -> str:
        """
        Generate expression rule code.

        Args:
            requirements: What the rule should do
            rule_inputs: List of rule input definitions
            existing_code: Existing code to modify

        Returns:
            Generated expression code
        """
        prompt_parts = ["Generate an Appian expression rule with the following requirements:\n"]
        prompt_parts.append(requirements)

        if rule_inputs:
            prompt_parts.append("\n\nRule Inputs:")
            for inp in rule_inputs:
                prompt_parts.append(
                    f"- {inp.get('name')} ({inp.get('type')}): {inp.get('description', '')}"
                )

        if existing_code:
            prompt_parts.append(f"\n\nExisting code to modify:\n{existing_code}")

        prompt_parts.append(
            "\n\nGenerate only the expression code, without explanations."
        )

        system_prompt = """You are an expert Appian developer. Generate clean, efficient
expression rule code following Appian best practices. Use appropriate SAIL functions
and handle edge cases properly."""

        generated_code = self.llm_client.generate(
            prompt="\n".join(prompt_parts),
            system_prompt=system_prompt,
            temperature=0.3,
        )

        return generated_code.strip()
