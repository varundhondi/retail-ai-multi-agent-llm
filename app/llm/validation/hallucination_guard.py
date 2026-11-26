"""
Hallucination Guard for verifying numerical grounding against EvidenceRegistry.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Sequence

from app.llm.exceptions import LLMGroundingValidationError
from app.llm.validation.evidence_registry import EvidenceRegistry

logger = logging.getLogger(__name__)


class HallucinationGuard:
    """
    Scans LLM output text for numerical metrics and verifies grounding against EvidenceRegistry.
    
    If unsupported or fabricated metrics are detected, raises LLMGroundingValidationError.
    """

    # Common structural numbers allowed without evidence lookup (e.g. ranking ranks, roadmap days)
    ALLOWED_STRUCTURAL_CONSTANTS: set[float] = {
        1.0, 2.0, 3.0, 4.0, 5.0, 10.0, 20.0, 30.0, 50.0, 90.0, 100.0, 180.0, 365.0
    }

    def __init__(self, registry: EvidenceRegistry) -> None:
        """Initialize HallucinationGuard with an EvidenceRegistry instance."""
        self._registry = registry

    def verify_text_grounding(
        self,
        text: str,
        dataset_id: str | None = None,
        workflow_id: str | None = None,
        tolerance: float = 0.02,
    ) -> bool:
        """
        Verify that all numerical figures mentioned in text exist in EvidenceRegistry.

        Args:
            text: Generated text string to verify.
            dataset_id: Scope dataset ID filter.
            workflow_id: Scope workflow ID filter.
            tolerance: Relative tolerance threshold for floating point numbers.

        Returns:
            bool: True if all extracted metrics are grounded in evidence.

        Raises:
            LLMGroundingValidationError: If unsupported/fabricated numbers are detected.
        """
        if not text:
            return True

        extracted_numbers = self._extract_numbers(text)
        if not extracted_numbers:
            return True

        grounded_numbers = self._registry.get_all_grounded_numbers(dataset_id=dataset_id, workflow_id=workflow_id)

        unsupported: list[float] = []

        for num in extracted_numbers:
            if num in self.ALLOWED_STRUCTURAL_CONSTANTS:
                continue

            # Check if num exists in grounded_numbers within tolerance
            is_grounded = any(abs(num - g_num) <= max(tolerance, abs(g_num * tolerance)) for g_num in grounded_numbers)

            if not is_grounded:
                unsupported.append(num)

        if unsupported:
            err_msg = (
                f"Hallucination Guard Violation: Detected {len(unsupported)} ungrounded/fabricated number(s) in LLM output: {unsupported}. "
                f"Grounded evidence numbers: {sorted(list(grounded_numbers))[:10]}"
            )
            logger.warning(err_msg)
            raise LLMGroundingValidationError(err_msg)

        logger.info(f"Hallucination Guard PASS: All {len(extracted_numbers)} numerical claims grounded in evidence.")
        return True

    def _extract_numbers(self, text: str) -> list[float]:
        """Extract all numerical values (integers, floats, percentages) from text."""
        # Find floats and integers while ignoring dates/UUIDs
        matches = re.findall(r"(?<![a-zA-Z0-9_\-])[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?%?", text)
        numbers: list[float] = []

        for match in matches:
            cleaned = match.rstrip("%")
            try:
                val = float(cleaned)
                numbers.append(val)
            except ValueError:
                pass

        return numbers
