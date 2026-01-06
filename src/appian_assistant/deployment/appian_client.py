"""
Appian API Client

Handles communication with Appian instance for deployment operations.
"""

from typing import Dict, List, Optional, Any
import requests
from pathlib import Path


class AppianDeploymentResult:
    """Result of a deployment operation."""

    def __init__(
        self,
        success: bool,
        object_uuid: str,
        object_name: str,
        message: str,
        errors: List[str] = None,
        warnings: List[str] = None,
    ):
        self.success = success
        self.object_uuid = object_uuid
        self.object_name = object_name
        self.message = message
        self.errors = errors or []
        self.warnings = warnings or []

    def __repr__(self):
        status = "SUCCESS" if self.success else "FAILED"
        return f"<AppianDeploymentResult {status}: {self.object_name} ({self.object_uuid})>"


class AppianClient:
    """
    Client for interacting with Appian APIs.

    Handles deployment of XML objects and retrieval of application state.
    """

    def __init__(self, base_url: str, api_key: str):
        """
        Initialize Appian client.

        Args:
            base_url: Base URL of the Appian instance
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Appian-API-Key": api_key,
                "Content-Type": "application/xml",
            }
        )

    def deploy_object(
        self, xml_content: str, object_type: str, object_name: str
    ) -> AppianDeploymentResult:
        """
        Deploy an Appian object via the import API.

        Args:
            xml_content: XML content to deploy
            object_type: Type of object being deployed
            object_name: Name of the object

        Returns:
            AppianDeploymentResult with deployment status
        """
        endpoint = f"{self.base_url}/suite/api/latest/designer/import"

        try:
            response = self.session.post(endpoint, data=xml_content.encode("utf-8"))

            if response.status_code == 200:
                # Parse response for UUID and validation results
                result_data = self._parse_deployment_response(response.text)

                return AppianDeploymentResult(
                    success=True,
                    object_uuid=result_data.get("uuid", "unknown"),
                    object_name=object_name,
                    message=f"Successfully deployed {object_type}: {object_name}",
                    warnings=result_data.get("warnings", []),
                )
            else:
                error_message = self._parse_error_response(response)
                return AppianDeploymentResult(
                    success=False,
                    object_uuid="unknown",
                    object_name=object_name,
                    message=f"Deployment failed: {error_message}",
                    errors=[error_message],
                )

        except Exception as e:
            return AppianDeploymentResult(
                success=False,
                object_uuid="unknown",
                object_name=object_name,
                message=f"Deployment error: {str(e)}",
                errors=[str(e)],
            )

    def get_object(self, uuid: str) -> Optional[str]:
        """
        Retrieve an object's XML by UUID.

        Args:
            uuid: UUID of the object

        Returns:
            XML content if found, None otherwise
        """
        endpoint = f"{self.base_url}/suite/api/latest/designer/export/{uuid}"

        try:
            response = self.session.get(endpoint)
            if response.status_code == 200:
                return response.text
            return None
        except Exception as e:
            print(f"Error retrieving object {uuid}: {e}")
            return None

    def validate_connection(self) -> tuple[bool, str]:
        """
        Validate connection to Appian instance.

        Returns:
            Tuple of (is_valid, message)
        """
        try:
            # Try a simple API call to verify connection
            endpoint = f"{self.base_url}/suite/api/latest/health"
            response = self.session.get(endpoint, timeout=10)

            if response.status_code == 200:
                return True, "Connection successful"
            else:
                return False, f"Connection failed: HTTP {response.status_code}"
        except Exception as e:
            return False, f"Connection error: {str(e)}"

    def _parse_deployment_response(self, response_text: str) -> Dict[str, Any]:
        """Parse deployment response for results."""
        # This is a simplified parser
        # In a real implementation, parse the XML/JSON response properly
        result = {"uuid": "unknown", "warnings": []}

        # Try to extract UUID from response
        import re

        uuid_match = re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", response_text)
        if uuid_match:
            result["uuid"] = uuid_match.group(0)

        return result

    def _parse_error_response(self, response: requests.Response) -> str:
        """Parse error response for error message."""
        try:
            # Try to get error from response body
            if response.text:
                return response.text[:500]  # Truncate long errors
            return f"HTTP {response.status_code}"
        except:
            return f"HTTP {response.status_code}"


class MockAppianClient(AppianClient):
    """
    Mock Appian client for testing and dry-run mode.

    Simulates deployment without actually connecting to Appian.
    """

    def __init__(self):
        # Don't call super().__init__() to avoid requiring credentials
        self.deployed_objects: List[Dict[str, Any]] = []

    def deploy_object(
        self, xml_content: str, object_type: str, object_name: str
    ) -> AppianDeploymentResult:
        """Simulate deployment."""
        import uuid
        import re

        # Extract UUID from XML if present
        uuid_match = re.search(
            r"<uuid>([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})</uuid>",
            xml_content,
        )
        object_uuid = uuid_match.group(1) if uuid_match else str(uuid.uuid4())

        # Store deployment
        self.deployed_objects.append(
            {
                "uuid": object_uuid,
                "name": object_name,
                "type": object_type,
                "xml": xml_content,
            }
        )

        return AppianDeploymentResult(
            success=True,
            object_uuid=object_uuid,
            object_name=object_name,
            message=f"[DRY RUN] Would deploy {object_type}: {object_name}",
            warnings=["This is a dry run - no actual deployment occurred"],
        )

    def get_object(self, uuid: str) -> Optional[str]:
        """Retrieve from mock storage."""
        for obj in self.deployed_objects:
            if obj["uuid"] == uuid:
                return obj["xml"]
        return None

    def validate_connection(self) -> tuple[bool, str]:
        """Mock validation always succeeds."""
        return True, "[DRY RUN] Mock connection active"
