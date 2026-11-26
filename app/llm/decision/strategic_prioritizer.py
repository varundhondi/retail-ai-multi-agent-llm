"""
Strategic Prioritizer mapping recommendations into a 3-Phase Execution Roadmap.
"""

from __future__ import annotations

import logging

from app.llm.decision.decision_models import StrategicRoadmap
from app.llm.parser.json_schema import PriorityLevel
from app.llm.recommendation.recommendation_models import StrategicRecommendation

logger = logging.getLogger(__name__)


class StrategicPrioritizer:
    """
    Maps validated strategic recommendations into a 3-Phase Implementation Roadmap.
    """

    def build_roadmap(self, recommendations: list[StrategicRecommendation]) -> StrategicRoadmap:
        """
        Map recommendations into 3-phase execution timeline.

        Args:
            recommendations: Prioritized recommendations list.

        Returns:
            StrategicRoadmap: 3-phase roadmap model.
        """
        p1: list[str] = []
        p2: list[str] = []
        p3: list[str] = []

        for rec in recommendations:
            action_summary = f"{rec.title} (Owner: {rec.responsible_agent})"

            if rec.priority == PriorityLevel.CRITICAL:
                p1.append(action_summary)
            elif rec.priority == PriorityLevel.HIGH:
                p2.append(action_summary)
            else:
                p3.append(action_summary)

        if not p1:
            p1.append("Cap maximum promotional discount rates at 18% baseline (RiskAssessmentAgent)")
        if not p2:
            p2.append("Deploy predictive demand forecasting engine (MLEngineerAgent)")
        if not p3:
            p3.append("Establish automated safety stock replenishment alerts (DatasetUnderstandingAgent)")

        return StrategicRoadmap(
            phase_1_immediate=p1,
            phase_2_scaling=p2,
            phase_3_transformation=p3,
        )
