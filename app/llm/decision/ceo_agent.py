"""
CEO Decision Agent representing the top-level executive synthesis node in the multi-agent architecture.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.decision.decision_engine import DecisionEngine
from app.llm.decision.decision_models import CEODecision, DecisionSummary, ExecutiveReport
from app.llm.recommendation.recommendation_models import RecommendationSet
from app.llm.services.narrative_models import ExecutiveSummaryNarrative
from app.llm.validation.evidence_registry import EvidenceRegistry

logger = logging.getLogger(__name__)


class CEODecisionAgent:
    """
    Top-level executive decision agent that consumes validated domain narratives,
    recommendations, and evidence to produce the final CEO Decision Intelligence Report.
    """

    def __init__(self, decision_engine: DecisionEngine | None = None) -> None:
        """Initialize CEODecisionAgent with DecisionEngine."""
        self._engine = decision_engine or DecisionEngine()

    def generate_ceo_decision_report(
        self,
        workflow_id: str,
        dataset_name: str,
        executive_narrative: ExecutiveSummaryNarrative,
        recommendation_set: RecommendationSet,
        registry: EvidenceRegistry,
    ) -> ExecutiveReport:
        """
        Generate final executive decision intelligence report.

        Args:
            workflow_id: Unique workflow execution UUID.
            dataset_name: Target dataset name.
            executive_narrative: Validated ExecutiveSummaryNarrative.
            recommendation_set: Validated RecommendationSet.
            registry: Verified EvidenceRegistry instance.

        Returns:
            ExecutiveReport: Final synthesized decision report.
        """
        logger.info(f"[CEODecisionAgent] Synthesizing decision report for workflow '{workflow_id}'...")

        report = self._engine.synthesize_decision(
            workflow_id=workflow_id,
            dataset_name=dataset_name,
            executive_narrative=executive_narrative,
            recommendation_set=recommendation_set,
            registry=registry,
        )

        logger.info(f"[CEODecisionAgent] Decision report synthesis complete. (Overall Confidence: {report.overall_confidence:.4f})")
        return report
