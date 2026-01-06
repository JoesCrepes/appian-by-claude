"""
Deployment Orchestrator

Manages the deployment process including dependency ordering,
validation, and human review gates.
"""

from typing import List, Dict, Optional, Any
from pathlib import Path

from .appian_client import AppianClient, AppianDeploymentResult
from ..core.architecture_index import ArchitectureIndex, AppianObject


class DeploymentPlan:
    """Represents a plan for deploying one or more objects."""

    def __init__(self):
        self.objects: List[Dict[str, Any]] = []
        self.dependencies: Dict[str, List[str]] = {}

    def add_object(
        self,
        uuid: str,
        name: str,
        object_type: str,
        xml_content: str,
        dependencies: List[str] = None,
    ):
        """Add an object to the deployment plan."""
        self.objects.append(
            {
                "uuid": uuid,
                "name": name,
                "type": object_type,
                "xml": xml_content,
            }
        )
        if dependencies:
            self.dependencies[uuid] = dependencies

    def get_deployment_order(self) -> List[Dict[str, Any]]:
        """
        Get objects in dependency order (dependencies first).

        Returns:
            List of objects in deployment order
        """
        # Simple topological sort
        deployed = set()
        ordered = []

        def can_deploy(obj):
            uuid = obj["uuid"]
            if uuid not in self.dependencies:
                return True
            return all(dep in deployed for dep in self.dependencies[uuid])

        remaining = self.objects.copy()

        while remaining:
            # Find objects that can be deployed
            deployable = [obj for obj in remaining if can_deploy(obj)]

            if not deployable:
                # Circular dependency or missing dependency
                # Deploy remaining in original order
                ordered.extend(remaining)
                break

            # Deploy these objects
            for obj in deployable:
                ordered.append(obj)
                deployed.add(obj["uuid"])
                remaining.remove(obj)

        return ordered


class DeploymentOrchestrator:
    """
    Orchestrates the deployment of Appian objects.

    Handles dependency ordering, validation, and deployment execution.
    """

    def __init__(
        self,
        appian_client: AppianClient,
        architecture_index: ArchitectureIndex,
        require_review: bool = True,
    ):
        self.appian_client = appian_client
        self.architecture_index = architecture_index
        self.require_review = require_review

    def deploy(
        self, plan: DeploymentPlan, auto_approve: bool = False
    ) -> List[AppianDeploymentResult]:
        """
        Execute a deployment plan.

        Args:
            plan: The deployment plan to execute
            auto_approve: Skip human review if True

        Returns:
            List of deployment results
        """
        results = []

        # Get deployment order
        ordered_objects = plan.get_deployment_order()

        # Human review gate
        if self.require_review and not auto_approve:
            if not self._request_approval(ordered_objects):
                print("Deployment cancelled by user.")
                return []

        # Deploy each object in order
        for obj in ordered_objects:
            result = self.appian_client.deploy_object(
                xml_content=obj["xml"],
                object_type=obj["type"],
                object_name=obj["name"],
            )

            results.append(result)

            # Update architecture index if successful
            if result.success:
                self._update_index_after_deployment(obj, result)

            # Stop on first failure
            if not result.success:
                print(f"Deployment failed: {result.message}")
                print("Stopping deployment process.")
                break

        return results

    def _request_approval(self, objects: List[Dict[str, Any]]) -> bool:
        """
        Request human approval for deployment.

        Args:
            objects: Objects to be deployed

        Returns:
            True if approved, False if rejected
        """
        print("\n" + "=" * 60)
        print("DEPLOYMENT REVIEW")
        print("=" * 60)
        print(f"\nThe following {len(objects)} object(s) will be deployed:\n")

        for i, obj in enumerate(objects, 1):
            print(f"{i}. {obj['type'].upper()}: {obj['name']}")
            print(f"   UUID: {obj['uuid']}")

        print("\n" + "-" * 60)
        response = input("\nApprove deployment? (yes/no): ").strip().lower()

        return response in ("yes", "y")

    def _update_index_after_deployment(
        self, obj: Dict[str, Any], result: AppianDeploymentResult
    ):
        """Update architecture index after successful deployment."""
        from ..core.architecture_index import AppianObject, AppianObjectType

        # Create or update object in index
        appian_obj = AppianObject(
            uuid=result.object_uuid,
            name=obj["name"],
            object_type=AppianObjectType(obj["type"]),
            description=f"Deployed via AI Assistant",
        )

        self.architecture_index.add_object(appian_obj)
        self.architecture_index.save()

    def validate_plan(self, plan: DeploymentPlan) -> tuple[bool, List[str]]:
        """
        Validate a deployment plan before execution.

        Args:
            plan: The plan to validate

        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []

        # Check for missing dependencies
        all_uuids = {obj["uuid"] for obj in plan.objects}

        for uuid, deps in plan.dependencies.items():
            for dep_uuid in deps:
                if dep_uuid not in all_uuids:
                    # Check if dependency exists in architecture index
                    if not self.architecture_index.get_object(dep_uuid):
                        issues.append(
                            f"Missing dependency: {dep_uuid} required by {uuid}"
                        )

        # Check for circular dependencies
        if self._has_circular_dependency(plan):
            issues.append("Circular dependency detected in deployment plan")

        return len(issues) == 0, issues

    def _has_circular_dependency(self, plan: DeploymentPlan) -> bool:
        """Check if plan has circular dependencies."""
        visited = set()
        rec_stack = set()

        def is_cyclic(uuid: str) -> bool:
            visited.add(uuid)
            rec_stack.add(uuid)

            if uuid in plan.dependencies:
                for dep in plan.dependencies[uuid]:
                    if dep not in visited:
                        if is_cyclic(dep):
                            return True
                    elif dep in rec_stack:
                        return True

            rec_stack.remove(uuid)
            return False

        for obj in plan.objects:
            if obj["uuid"] not in visited:
                if is_cyclic(obj["uuid"]):
                    return True

        return False
