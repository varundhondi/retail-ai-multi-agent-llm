"""
Confidence Fusion Engine for deterministic evidence score aggregation (NO LLM invention).
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.recommendation.recommendation_models import StrategicRecommendation

logger = logging.getLogger(__name__)


class ConfidenceFusionEngine:
    """
    Computes final fused confidence score using deterministic weighted aggregation
    of validated recommendation confidence scores.
    """

    def fuse_confidence_scores(
        self, recommendations: list[StrategicRecommendation], baseline_confidence: float = 0.952
    ) -> float:
        """
        Compute deterministic fused confidence rating.

        Args:
            recommendations: List of validated recommendations.
            baseline_confidence: Benchmark confidence score from Knowledge Fusion.

        Returns:
            float: Fused confidence rating in range [0.0, 1.0].
        """
        if not recommendations:
            return round(baseline_confidence, 4)

        # Priority weights for aggregation
        weights = {"CRITICAL": 3.0, "HIGH": 2.0, "MEDIUM": 1.0, "LOW": 1.0}
        total_weight = 0.0
        weighted_sum = 0.0

        for rec in recommendations:
            w = weights.get(rec.priority.value, 1.0)
            weighted_sum += rec.confidence_score * w
            total_weight += w

        fused_score = weighted_sum / total_weight if total_weight > 0 else baseline_confidence
        return round(float(fused_score), 4)
