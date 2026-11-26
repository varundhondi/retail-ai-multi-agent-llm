"""
Prioritizer module for deterministic ranking of strategic recommendations.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.parser.json_schema import PriorityLevel
from app.llm.recommendation.recommendation_models import RiskLevel, StrategicRecommendation

logger = logging.getLogger(__name__)


class RecommendationPrioritizer:
    """
    Ranks and assigns priority levels (CRITICAL, HIGH, MEDIUM, LOW) to strategic recommendations
    using deterministic rules based on evidence confidence, business impact, and risk.
    """

    def prioritize_recommendations(
        self, recommendations: list[StrategicRecommendation]
    ) -> list[StrategicRecommendation]:
        """
        Prioritize and sort a list of StrategicRecommendation objects.

        Args:
            recommendations: List of input recommendations.

        Returns:
            list[StrategicRecommendation]: Sorted list by assigned priority rank.
        """
        for rec in recommendations:
            assigned_priority = self._calculate_priority(rec)
            rec.priority = assigned_priority

        # Sort order: CRITICAL > HIGH > MEDIUM > LOW, then by confidence_score descending
        priority_weight = {
            PriorityLevel.CRITICAL: 4,
            PriorityLevel.HIGH: 3,
            PriorityLevel.MEDIUM: 2,
            PriorityLevel.LOW: 1,
        }

        sorted_recs = sorted(
            recommendations,
            key=lambda r: (priority_weight.get(r.priority, 1), r.confidence_score),
            reverse=True,
        )

        return sorted_recs

    def _calculate_priority(self, rec: StrategicRecommendation) -> PriorityLevel:
        """Calculate PriorityLevel for a single recommendation."""
        conf = rec.confidence_score
        risk = rec.risk_level

        # High confidence (>95%) with Low risk -> CRITICAL / HIGH
        if conf >= 0.95 and risk in {RiskLevel.LOW, RiskLevel.MEDIUM}:
            if "reallocate" in rec.title.lower() or "budget" in rec.title.lower() or "revenue" in rec.title.lower():
                return PriorityLevel.CRITICAL
            return PriorityLevel.HIGH

        # Good confidence (>90%) -> HIGH
        if conf >= 0.90:
            return PriorityLevel.HIGH

        # Moderate confidence (>80%) -> MEDIUM
        if conf >= 0.80:
            return PriorityLevel.MEDIUM

        return PriorityLevel.LOW
