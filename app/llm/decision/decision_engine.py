"""
Decision Engine coordinating conflict resolution, confidence fusion, and report building.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.decision.confidence_fusion import ConfidenceFusionEngine
from app.llm.decision.conflict_resolver import ConflictResolver
from app.llm.decision.decision_models import CEODecision, DecisionSummary, ExecutiveReport
from app.llm.decision.executive_report_builder import ExecutiveReportBuilder
from app.llm.decision.strategic_prioritizer import StrategicPrioritizer
from app.llm.recommendation.recommendation_models import RecommendationSet
from app.llm.services.narrative_models import ExecutiveSummaryNarrative
from app.llm.validation.evidence_registry import EvidenceRegistry

logger = logging.getLogger(__name__)


class DecisionEngine:
    """
    Coordinates conflict resolution, confidence fusion, strategic prioritization,
    and final executive decision report synthesis.
    """

    def __init__(
        self,
        conflict_resolver: ConflictResolver | None = None,
        confidence_fusion: ConfidenceFusionEngine | None = None,
        prioritizer: StrategicPrioritizer | None = None,
        report_builder: ExecutiveReportBuilder | None = None,
    ) -> None:
        """Initialize DecisionEngine with component services."""
        self._resolver = conflict_resolver or ConflictResolver()
        self._fusion = confidence_fusion or ConfidenceFusionEngine()
        self._prioritizer = prioritizer or StrategicPrioritizer()
        self._report_builder = report_builder or ExecutiveReportBuilder()

    def synthesize_decision(
        self,
        workflow_id: str,
        dataset_name: str,
        executive_narrative: ExecutiveSummaryNarrative,
        recommendation_set: RecommendationSet,
        registry: EvidenceRegistry,
    ) -> ExecutiveReport:
        """
        Synthesize final Executive Decision Report from validated narratives and recommendations.

        Args:
            workflow_id: Unique workflow execution UUID.
            dataset_name: Target dataset name.
            executive_narrative: Executive summary narrative object.
            recommendation_set: Validated recommendation set object.
            registry: Verified EvidenceRegistry instance.

        Returns:
            ExecutiveReport: Comprehensive decision intelligence report.
        """
        recs = recommendation_set.recommendations

        # 1. Mediate Strategic Conflicts
        conflicts = self._resolver.resolve_conflicts(recs, registry)

        # 2. Fuse Evidence Confidence Scores
        fused_conf = self._fusion.fuse_confidence_scores(recs, baseline_confidence=executive_narrative.confidence_score)

        # 3. Build 3-Phase Implementation Roadmap
        roadmap = self._prioritizer.build_roadmap(recs)

        # 4. Synthesize Final Executive Report
        report = self._report_builder.build_report(
            workflow_id=workflow_id,
            dataset_name=dataset_name,
            executive_narrative=executive_narrative,
            recommendations=recs,
            roadmap=roadmap,
            fused_confidence=fused_conf,
            evidence_registry=registry,
            conflicts=conflicts,
        )

        logger.info(f"Synthesized final Executive Decision Report for workflow '{workflow_id}' (Confidence: {fused_conf:.4f})")
        return report
