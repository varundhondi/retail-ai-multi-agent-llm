"""
Validator for checking structural completeness, non-empty fields, and formatting rules.
"""

from __future__ import annotations

import logging
from typing import Any

from pydantic import BaseModel

from app.llm.exceptions import LLMResponseParsingError
from app.llm.parser.json_schema import ParsedCEODecision, ParsedExecutiveSummary, ParsedRecommendation

logger = logging.getLogger(__name__)


class OutputValidator:
    """
    Validates parsed output objects for structural completeness, non-empty fields, and domain constraints.
    """

    @classmethod
    def validate_recommendations(cls, recommendations: list[ParsedRecommendation]) -> bool:
        """
        Validate list of ParsedRecommendation objects.

        Args:
            recommendations: List of recommendation models.

        Returns:
            bool: True if valid.

        Raises:
            LLMResponseParsingError: If list is empty or any item lacks required fields.
        """
        if not recommendations:
            raise LLMResponseParsingError("Output validation failed: Recommendations list is empty.")

        for idx, rec in enumerate(recommendations, 1):
            if not rec.title or len(rec.title.strip()) < 3:
                raise LLMResponseParsingError(f"Recommendation #{idx} title is too short or empty.")
            if not rec.description or len(rec.description.strip()) < 10:
                raise LLMResponseParsingError(f"Recommendation #{idx} description is incomplete.")
            if not rec.expected_impact:
                raise LLMResponseParsingError(f"Recommendation #{idx} missing expected_impact statement.")
            if not rec.supporting_evidence:
                raise LLMResponseParsingError(f"Recommendation #{idx} missing supporting_evidence reference.")

        return True

    @classmethod
    def validate_executive_summary(cls, summary: ParsedExecutiveSummary) -> bool:
        """
        Validate completeness of ParsedExecutiveSummary model.

        Args:
            summary: ParsedExecutiveSummary model.

        Returns:
            bool: True if valid.

        Raises:
            LLMResponseParsingError: If summary fields are invalid.
        """
        if not summary.dataset_name:
            raise LLMResponseParsingError("Executive summary missing dataset_name.")
        if not summary.summary_narrative or len(summary.summary_narrative.strip()) < 20:
            raise LLMResponseParsingError("Executive summary narrative is empty or too short.")

        cls.validate_recommendations(summary.recommendations)
        return True

    @classmethod
    def validate_ceo_decision(cls, decision: ParsedCEODecision) -> bool:
        """
        Validate completeness of ParsedCEODecision model.

        Args:
            decision: ParsedCEODecision model.

        Returns:
            bool: True if valid.

        Raises:
            LLMResponseParsingError: If decision structure is incomplete.
        """
        if not decision.workflow_id:
            raise LLMResponseParsingError("CEO decision report missing workflow_id.")
        if not decision.executive_summary or len(decision.executive_summary.strip()) < 20:
            raise LLMResponseParsingError("CEO decision report executive summary is incomplete.")

        cls.validate_recommendations(decision.recommendations)
        return True
