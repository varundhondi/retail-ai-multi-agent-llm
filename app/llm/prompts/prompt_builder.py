"""
PromptBuilder utility for constructing formatted LLMRequest payloads.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.models import LLMRequest
from app.llm.prompts.prompt_templates import PROMPT_TEMPLATES
from app.llm.prompts.system_prompt import SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class PromptBuilder:
    """
    Builder utility for creating structured, provider-agnostic LLMRequest objects.
    
    Ensures global system prompts are injected and template placeholders are safely populated.
    """

    def __init__(self, system_prompt: str = SYSTEM_PROMPT) -> None:
        """Initialize the PromptBuilder with default or custom system prompt."""
        self._system_prompt = system_prompt

    def build_request(
        self,
        template_name: str,
        template_vars: dict[str, Any],
        temperature: float | None = None,
        max_tokens: int | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> LLMRequest:
        """
        Format a registered prompt template with variables and wrap in LLMRequest.

        Args:
            template_name: Registered key name in PROMPT_TEMPLATES.
            template_vars: Dictionary of key-value pairs matching template placeholders.
            temperature: Optional per-request temperature override.
            max_tokens: Optional per-request max tokens override.
            metadata: Optional tracing metadata dictionary.

        Returns:
            LLMRequest: Formatted request object.

        Raises:
            KeyError: If template_name is not registered in PROMPT_TEMPLATES.
        """
        if template_name not in PROMPT_TEMPLATES:
            raise KeyError(f"Prompt template '{template_name}' is not registered. Available: {list(PROMPT_TEMPLATES.keys())}")

        template_str = PROMPT_TEMPLATES[template_name]

        # Safely convert all template variable values to clean strings
        safe_vars = {k: self._format_var_value(v) for k, v in template_vars.items()}

        try:
            formatted_prompt = template_str.format(**safe_vars)
        except KeyError as exc:
            missing_key = str(exc).strip("'")
            logger.warning(f"Missing key '{missing_key}' when formatting template '{template_name}'. Supplying default.")
            safe_vars[missing_key] = "N/A"
            formatted_prompt = template_str.format_map(safe_vars)

        req_metadata = metadata.copy() if metadata else {}
        req_metadata["template_name"] = template_name

        return LLMRequest(
            prompt=formatted_prompt,
            system_prompt=self._system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            metadata=req_metadata,
        )

    def _format_var_value(self, val: Any) -> str:
        """Format arbitrary variable value into clean prompt-safe string."""
        if val is None:
            return "N/A"
        if isinstance(val, (dict, list)):
            import json
            return json.dumps(val, indent=2)
        return str(val)
