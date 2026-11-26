"""
Robust JSON extractor and Pydantic response parser for raw LLM text outputs.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Type, TypeVar

from pydantic import BaseModel, ValidationError

from app.llm.exceptions import LLMResponseParsingError

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class ResponseParser:
    """
    Parses raw LLM text outputs into validated Pydantic models with robust JSON extraction and repair heuristics.
    """

    @classmethod
    def extract_json_dict(cls, raw_text: str) -> dict[str, Any]:
        """
        Extract a JSON dictionary from raw LLM text string.

        Args:
            raw_text: Text string returned by LLM provider.

        Returns:
            dict[str, Any]: Parsed JSON dictionary.

        Raises:
            LLMResponseParsingError: If valid JSON cannot be extracted or parsed.
        """
        if not raw_text or not raw_text.strip():
            raise LLMResponseParsingError("Raw LLM response string is empty.")

        text = raw_text.strip()

        # Regex Search 1: Fenced markdown ```json ... ```
        json_fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if json_fence_match:
            candidate = json_fence_match.group(1)
            parsed = cls._try_json_loads(candidate)
            if parsed is not None:
                return parsed

        # Regex Search 2: Direct outermost curly brace pair { ... }
        brace_match = re.search(r"(\{.*\})", text, re.DOTALL)
        if brace_match:
            candidate = brace_match.group(1)
            parsed = cls._try_json_loads(candidate)
            if parsed is not None:
                return parsed

        # Direct Parse Attempt
        parsed = cls._try_json_loads(text)
        if parsed is not None:
            return parsed

        raise LLMResponseParsingError(
            f"Failed to extract valid JSON payload from LLM output. Preview: {text[:150]}..."
        )

    @classmethod
    def parse_model(cls, raw_text: str, schema_cls: Type[T]) -> T:
        """
        Extract JSON from raw LLM output and instantiate target Pydantic schema model.

        Args:
            raw_text: Raw response string from LLM provider.
            schema_cls: Target Pydantic model class.

        Returns:
            T: Validated Pydantic model instance.

        Raises:
            LLMResponseParsingError: If parsing or Pydantic validation fails.
        """
        json_dict = cls.extract_json_dict(raw_text)

        try:
            return schema_cls.parse_obj(json_dict)
        except ValidationError as exc:
            logger.error(f"Pydantic schema validation failed for {schema_cls.__name__}: {exc}")
            raise LLMResponseParsingError(
                f"LLM response failed schema validation for {schema_cls.__name__}: {exc}"
            ) from exc

    @classmethod
    def _try_json_loads(cls, json_str: str) -> dict[str, Any] | None:
        """Attempt to parse string as JSON with basic repair heuristics."""
        try:
            res = json.loads(json_str)
            if isinstance(res, dict):
                return res
        except Exception:
            pass

        # Heuristic 1: Remove trailing commas in JSON objects/arrays
        repaired = re.sub(r",\s*([\}\]])", r"\1", json_str)
        try:
            res = json.loads(repaired)
            if isinstance(res, dict):
                return res
        except Exception:
            pass

        return None
