"""
Main Assistant Orchestrator

Coordinates all components to execute end-to-end task processing.
"""

from typing import Dict, Any, Optional
from pathlib import Path

from .config import Config
from .core.architecture_index import ArchitectureIndex
from .core.templates import TemplateManager
from .core.task_parser import TaskParser, TaskAnalyzer, TaskIntent
from .core.xml_transformer import XMLTransformer
from .core.uuid_manager import UUIDManager
from .generators.llm_client import create_llm_client, LLMProvider
from .generators.sail_generator import SAILGenerator, ExpressionRuleGenerator
from .deployment.appian_client import AppianClient, MockAppianClient
from .deployment.orchestrator import DeploymentOrchestrator, DeploymentPlan


class AppianAssistant:
    """
    Main orchestrator for the AI-Powered Appian Development Assistant.

    Coordinates all components to process natural language tasks and
    generate deployable Appian objects.
    """

    def __init__(self, config: Optional[Config] = None, dry_run: bool = True):
        """
        Initialize the assistant.

        Args:
            config: Configuration object (loads from env if not provided)
            dry_run: If True, use mock client instead of real Appian connection
        """
        self.config = config or Config.load()
        self.config.ensure_paths()
        self.dry_run = dry_run

        # Initialize core components
        self.architecture_index = ArchitectureIndex(
            self.config.paths.architecture_index
        )
        self.template_manager = TemplateManager(
            self.config.paths.templates, self.config.appian.version
        )
        self.xml_transformer = XMLTransformer(self.template_manager)
        self.uuid_manager = UUIDManager(
            self.config.paths.architecture_index.parent / "uuid_registry.json"
        )

        # Initialize task processing
        self.task_parser = TaskParser()
        self.task_analyzer = TaskAnalyzer(self.architecture_index)

        # Initialize LLM client
        if self.config.llm.anthropic_api_key or self.config.llm.openai_api_key or self.config.llm.gemini_api_key:
            # Select API key based on provider
            if self.config.llm.provider == "anthropic":
                api_key = self.config.llm.anthropic_api_key
            elif self.config.llm.provider == "openai":
                api_key = self.config.llm.openai_api_key
            elif self.config.llm.provider == "gemini":
                api_key = self.config.llm.gemini_api_key
            else:
                api_key = None

            if api_key:
                self.llm_client = create_llm_client(
                    provider=LLMProvider(self.config.llm.provider),
                    api_key=api_key,
                    model=self.config.llm.model,
                )
            else:
                print(f"Warning: No API key configured for provider '{self.config.llm.provider}'. Code generation will fail.")
                self.llm_client = None
        else:
            print("Warning: No LLM API key configured. Code generation will fail.")
            self.llm_client = None

        # Initialize generators
        if self.llm_client:
            self.sail_generator = SAILGenerator(
                self.llm_client, self.config.paths.component_library
            )
            self.expression_generator = ExpressionRuleGenerator(self.llm_client)
        else:
            self.sail_generator = None
            self.expression_generator = None

        # Initialize deployment client
        if dry_run or self.config.deployment.dry_run_mode:
            self.appian_client = MockAppianClient()
            print("Running in DRY RUN mode - no actual deployments will occur")
        else:
            self.appian_client = AppianClient(
                self.config.appian.base_url, self.config.appian.api_key
            )

        self.deployment_orchestrator = DeploymentOrchestrator(
            self.appian_client,
            self.architecture_index,
            require_review=self.config.deployment.require_human_review,
        )

    def process_task(
        self, task_description: str, auto_approve: bool = False
    ) -> Dict[str, Any]:
        """
        Process a natural language task end-to-end.

        Args:
            task_description: Natural language description of the task
            auto_approve: Skip human review if True

        Returns:
            Dictionary with processing results
        """
        print(f"\n{'='*60}")
        print("TASK PROCESSING")
        print(f"{'='*60}\n")
        print(f"Task: {task_description}\n")

        # Step 1: Parse task
        print("Step 1: Analyzing task...")
        intent = self.task_parser.parse(task_description)
        print(f"  Operation: {intent.operation.value}")
        print(f"  Object Type: {intent.object_type.value}")
        print(f"  Object Name: {intent.object_name or '(to be determined)'}")
        print(f"  Confidence: {intent.confidence:.0%}")

        if intent.suggested_patterns:
            print(f"  Suggested Patterns: {', '.join(intent.suggested_patterns)}")

        # Step 2: Analyze context
        print("\nStep 2: Gathering context...")
        analysis = self.task_analyzer.analyze(intent)
        print(f"  {analysis['recommended_approach']}")

        if analysis["existing_object"]:
            print(f"  Found existing object: {analysis['existing_object'].name}")

        # Step 3: Generate code
        print("\nStep 3: Generating code...")
        if not self.sail_generator:
            print("  ERROR: LLM client not configured")
            return {"success": False, "error": "LLM client not configured"}

        code = self._generate_code(intent, analysis)
        print(f"  Generated {len(code)} characters of code")

        # Step 4: Create XML
        print("\nStep 4: Creating XML...")
        object_name = intent.object_name or f"Generated{intent.object_type.value.title()}"

        # Get or generate UUID
        existing_uuid = self.uuid_manager.get_uuid(object_name)
        if existing_uuid:
            object_uuid = existing_uuid
            print(f"  Using existing UUID: {object_uuid}")
        else:
            object_uuid = self.uuid_manager.generate_uuid(
                object_name, intent.object_type.value
            )
            print(f"  Generated new UUID: {object_uuid}")

        xml = self.xml_transformer.create_xml(
            object_type=intent.object_type,
            name=object_name,
            description=intent.description,
            code=code,
            uuid=object_uuid,
        )
        print(f"  Created XML ({len(xml)} bytes)")

        # Step 5: Create deployment plan
        print("\nStep 5: Creating deployment plan...")
        plan = DeploymentPlan()
        plan.add_object(
            uuid=object_uuid,
            name=object_name,
            object_type=intent.object_type.value,
            xml_content=xml,
        )

        # Validate plan
        is_valid, issues = self.deployment_orchestrator.validate_plan(plan)
        if not is_valid:
            print("  ERROR: Invalid deployment plan:")
            for issue in issues:
                print(f"    - {issue}")
            return {"success": False, "errors": issues}

        print("  Deployment plan validated successfully")

        # Step 6: Deploy
        print("\nStep 6: Deploying...")
        results = self.deployment_orchestrator.deploy(plan, auto_approve=auto_approve)

        # Summary
        print(f"\n{'='*60}")
        print("DEPLOYMENT RESULTS")
        print(f"{'='*60}\n")

        for result in results:
            status = "✓ SUCCESS" if result.success else "✗ FAILED"
            print(f"{status}: {result.object_name}")
            print(f"  Message: {result.message}")

            if result.warnings:
                print(f"  Warnings:")
                for warning in result.warnings:
                    print(f"    - {warning}")

            if result.errors:
                print(f"  Errors:")
                for error in result.errors:
                    print(f"    - {error}")

        success = all(r.success for r in results)

        return {
            "success": success,
            "intent": intent,
            "analysis": analysis,
            "code": code,
            "xml": xml,
            "deployment_results": results,
        }

    def _generate_code(self, intent: TaskIntent, analysis: Dict[str, Any]) -> str:
        """Generate code based on intent and analysis."""
        from .core.architecture_index import AppianObjectType

        existing_code = None
        if analysis["existing_object"] and analysis["existing_object"].file_path:
            # Load existing code if modifying
            try:
                with open(analysis["existing_object"].file_path, "r") as f:
                    existing_xml = f.read()
                    metadata = self.xml_transformer.extract_metadata_from_xml(
                        existing_xml
                    )
                    existing_code = metadata.get("code")
            except:
                pass

        if intent.object_type == AppianObjectType.INTERFACE:
            return self.sail_generator.generate(
                requirements=intent.description,
                suggested_patterns=intent.suggested_patterns,
                existing_code=existing_code,
            )
        elif intent.object_type == AppianObjectType.EXPRESSION_RULE:
            return self.expression_generator.generate(
                requirements=intent.description, existing_code=existing_code
            )
        else:
            # For other types, return a placeholder
            return "/* Generated code placeholder */"

    def get_architecture_summary(self) -> Dict[str, Any]:
        """Get a summary of the current architecture."""
        return self.architecture_index.get_summary()

    def list_objects(self, object_type: Optional[str] = None) -> list:
        """List all objects in the architecture index."""
        from .core.architecture_index import AppianObjectType

        if object_type:
            objects = self.architecture_index.find_objects(
                object_type=AppianObjectType(object_type)
            )
        else:
            objects = list(self.architecture_index.objects.values())

        return [
            {"name": obj.name, "type": obj.object_type.value, "uuid": obj.uuid}
            for obj in objects
        ]
