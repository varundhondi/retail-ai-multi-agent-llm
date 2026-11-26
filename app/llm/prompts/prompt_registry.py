"""
Registry for prompt template versioning and dynamic lookup.
"""

from __future__ import annotations

import logging

from app.llm.prompts.prompt_templates import PROMPT_TEMPLATES

logger = logging.getLogger(__name__)


class PromptRegistry:
    """
    Centralized registry for prompt templates with versioning support.
    """

    def __init__(self) -> None:
        """Initialize PromptRegistry and load default v1.0 templates."""
        self._registry: dict[str, dict[str, str]] = {}
        self._load_defaults()

    def _load_defaults(self) -> None:
        """Load built-in templates as version 'v1.0'."""
        for name, template in PROMPT_TEMPLATES.items():
            self.register_template(name, "v1.0", template)

    def register_template(self, name: str, version: str, template_str: str) -> None:
        """
        Register a prompt template string under a specific name and version.

        Args:
            name: Template identifier key (e.g., 'analytics_explanation').
            version: Version string tag (e.g., 'v1.0', 'v2.0').
            template_str: Template format string.
        """
        key = name.lower()
        if key not in self._registry:
            self._registry[key] = {}
        self._registry[key][version] = template_str
        logger.debug(f"Registered prompt template '{key}' ({version})")

    def get_template(self, name: str, version: str = "v1.0") -> str:
        """
        Retrieve a prompt template by name and version.

        Args:
            name: Template identifier key.
            version: Version tag. Default is 'v1.0'.

        Returns:
            str: Template format string.

        Raises:
            KeyError: If template name or version is not found in registry.
        """
        key = name.lower()
        if key not in self._registry:
            raise KeyError(f"Prompt template '{key}' not found in registry. Available: {list(self._registry.keys())}")
        if version not in self._registry[key]:
            raise KeyError(f"Version '{version}' for template '{key}' not found. Available versions: {list(self._registry[key].keys())}")
        return self._registry[key][version]

    def list_templates(self) -> dict[str, list[str]]:
        """Return a mapping of registered template names to available versions."""
        return {name: list(versions.keys()) for name, versions in self._registry.items()}
