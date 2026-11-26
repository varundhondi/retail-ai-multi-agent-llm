"""
Validator for checking grounding, supporting evidence citations, and structural validity of recommendations.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.exceptions import LLMGroundingValidationError
from app.llm.recommendation.recommendation_models import StrategicRecommendation

logger = logging.getLogger(__name__)


class RecommendationValidator:
    """
    Validates that every recommendation is strictly grounded in evidence IDs,
    contains required fields, and adheres to confidence and risk bounds.
    """

    @classmethod
    def validate_recommendation(
        cls, recommendation: StrategicRecommendation, valid_evidence_ids: set[str] | None = None
    ) -> bool:
        """
        Validate a single StrategicRecommendation.

        Args:
            recommendation: StrategicRecommendation instance.
            valid_evidence_ids: Optional set of allowed/registered EvidenceRegistry IDs.

        Returns:
            bool: True if valid.

        Raises:
            LLMGroundingValidationError: If recommendation lacks evidence IDs, has invalid confidence, or missing fields.
        """
        if not recommendation.title or len(recommendation.title.strip()) < 5:
            raise LLMGroundingValidationError(f"Recommendation ID '{recommendation.recommendation_id}' title is invalid or too short.")

        if not recommendation.description or len(recommendation.description.strip()) < 15:
            raise LLMGroundingValidationError(f"Recommendation ID '{recommendation.recommendation_id}' description is incomplete.")

        if not recommendation.supporting_evidence_ids:
            raise LLMGroundingValidationError(
                f"Recommendation '{recommendation.title}' violates grounding policy: Missing supporting_evidence_ids citation."
            )

        if valid_evidence_ids is not None:
            unsupported_ids = [eid for eid in recommendation.supporting_evidence_ids if eid not in valid_evidence_ids]
            if unsupported_ids:
                raise LLMGroundingValidationError(
                    f"Recommendation '{recommendation.title}' cites unsupported/unregistered evidence IDs: {unsupported_ids}."
                )

        if recommendation.confidence_score < 0.0 or recommendation.confidence_score > 1.0:
            raise LLMGroundingValidationError(
                f"Recommendation '{recommendation.title}' confidence {recommendation.confidence_score} outside allowed bounds [0.0, 1.0]."
            )

        logger.info(f"Recommendation '{recommendation.title}' passed grounding & evidence validation.")
        return True

    @classmethod
    def validate_recommendation_set(
        cls, rec_set: list[StrategicRecommendation], valid_evidence_ids: set[str] | None = None
    ) -> bool:
        """Validate an entire list of StrategicRecommendations."""
        if not rec_set:
            raise LLMGroundingValidationError("Recommendation set is empty.")

        for rec in rec_set:
            cls.validate_recommendation(rec, valid_evidence_ids)

        return True
