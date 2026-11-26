"""
Validator for confidence scores and evidence rating consistency.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.exceptions import LLMGroundingValidationError

logger = logging.getLogger(__name__)


class ConfidenceValidator:
    """
    Validates confidence scores in LLM outputs against allowable numeric bounds
    and consistency with Knowledge Fusion evidence.
    """

    @classmethod
    def validate_confidence(
        cls,
        confidence: float | int | None,
        expected_confidence: float | int | None = None,
        tolerance: float = 0.05,
    ) -> float:
        """
        Validate confidence score.

        Args:
            confidence: Confidence score generated or reported in LLM output.
            expected_confidence: Optional benchmark confidence score from Knowledge Fusion.
            tolerance: Allowed deviation tolerance when comparing to benchmark.

        Returns:
            float: Normalized confidence score (0.0 to 1.0).

        Raises:
            LLMGroundingValidationError: If score is missing, out of bounds, or deviates from evidence benchmark.
        """
        if confidence is None:
            raise LLMGroundingValidationError("Confidence score is missing from LLM response payload.")

        try:
            val = float(confidence)
        except (ValueError, TypeError) as exc:
            raise LLMGroundingValidationError(f"Confidence score '{confidence}' is not a valid number.") from exc

        # Normalize 0-100 percentage range to 0.0-1.0
        if val > 1.0 and val <= 100.0:
            val /= 100.0

        if val < 0.0 or val > 1.0:
            raise LLMGroundingValidationError(f"Confidence score {val} is outside allowed bounds [0.0, 1.0].")

        if expected_confidence is not None:
            exp_val = float(expected_confidence)
            if exp_val > 1.0 and exp_val <= 100.0:
                exp_val /= 100.0

            if abs(val - exp_val) > tolerance:
                logger.warning(
                    f"LLM invented inconsistent confidence score: {val:.3f} vs expected {exp_val:.3f}"
                )
                raise LLMGroundingValidationError(
                    f"LLM confidence score {val:.3f} deviates from verified Knowledge Fusion benchmark {exp_val:.3f} beyond tolerance {tolerance}."
                )

        return round(val, 4)
