"""
Dependency injection for FastAPI routes.
"""

from functools import lru_cache
from typing import Generator

from ..assistant import AppianAssistant
from ..config import Config


@lru_cache()
def get_config() -> Config:
    """Get cached configuration instance."""
    config = Config.load()
    config.ensure_paths()
    return config


def get_assistant(dry_run: bool = True) -> Generator[AppianAssistant, None, None]:
    """
    Dependency to get AppianAssistant instance.

    Args:
        dry_run: Whether to run in dry-run mode

    Yields:
        AppianAssistant instance
    """
    config = get_config()
    assistant = AppianAssistant(config=config, dry_run=dry_run)

    try:
        yield assistant
    finally:
        # Cleanup if needed
        pass
