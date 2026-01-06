"""
Configuration management for the Appian Assistant.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AppianConfig(BaseModel):
    """Configuration for Appian environment connection."""

    base_url: str = Field(default_factory=lambda: os.getenv("APPIAN_BASE_URL", ""))
    api_key: str = Field(default_factory=lambda: os.getenv("APPIAN_API_KEY", ""))
    version: str = Field(default_factory=lambda: os.getenv("APPIAN_VERSION", "25.3"))


class LLMConfig(BaseModel):
    """Configuration for LLM providers."""

    provider: str = Field(default_factory=lambda: os.getenv("DEFAULT_LLM_PROVIDER", "anthropic"))
    model: str = Field(default_factory=lambda: os.getenv("DEFAULT_MODEL", "claude-sonnet-4.0"))
    max_tokens: int = Field(default_factory=lambda: int(os.getenv("MAX_TOKENS", "4096")))
    temperature: float = Field(default_factory=lambda: float(os.getenv("TEMPERATURE", "0.7")))
    anthropic_api_key: Optional[str] = Field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY"))
    openai_api_key: Optional[str] = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))
    gemini_api_key: Optional[str] = Field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))


class PathConfig(BaseModel):
    """Configuration for file paths."""

    architecture_index: Path = Field(
        default_factory=lambda: Path(os.getenv("ARCHITECTURE_INDEX_PATH", "./data/architecture_index.json"))
    )
    templates: Path = Field(
        default_factory=lambda: Path(os.getenv("TEMPLATES_PATH", "./templates"))
    )
    component_library: Path = Field(
        default_factory=lambda: Path(os.getenv("COMPONENT_LIBRARY_PATH", "./component-library"))
    )
    output: Path = Field(
        default_factory=lambda: Path(os.getenv("OUTPUT_PATH", "./output"))
    )


class DeploymentConfig(BaseModel):
    """Configuration for deployment behavior."""

    enable_auto_deploy: bool = Field(
        default_factory=lambda: os.getenv("ENABLE_AUTO_DEPLOY", "false").lower() == "true"
    )
    require_human_review: bool = Field(
        default_factory=lambda: os.getenv("REQUIRE_HUMAN_REVIEW", "true").lower() == "true"
    )
    dry_run_mode: bool = Field(
        default_factory=lambda: os.getenv("DRY_RUN_MODE", "true").lower() == "true"
    )


class Config(BaseModel):
    """Main configuration object."""

    appian: AppianConfig = Field(default_factory=AppianConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    paths: PathConfig = Field(default_factory=PathConfig)
    deployment: DeploymentConfig = Field(default_factory=DeploymentConfig)

    @classmethod
    def load(cls) -> "Config":
        """Load configuration from environment."""
        return cls()

    def ensure_paths(self):
        """Ensure all configured paths exist."""
        self.paths.architecture_index.parent.mkdir(parents=True, exist_ok=True)
        self.paths.templates.mkdir(parents=True, exist_ok=True)
        self.paths.component_library.mkdir(parents=True, exist_ok=True)
        self.paths.output.mkdir(parents=True, exist_ok=True)
