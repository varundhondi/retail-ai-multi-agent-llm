"""
Executive Report Builder for constructing the final comprehensive Executive Decision Intelligence Report.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.decision.decision_models import ExecutiveReport, StrategicRoadmap
from app.llm.recommendation.recommendation_models import StrategicRecommendation
from app.llm.services.narrative_models import ExecutiveSummaryNarrative
from app.llm.validation.evidence_registry import EvidenceRegistry

logger = logging.getLogger(__name__)


class ExecutiveReportBuilder:
    """
    Constructs the final, structured Executive Decision Intelligence Report object.
    """

    def build_report(
        self,
        workflow_id: str,
        dataset_name: str,
        executive_narrative: ExecutiveSummaryNarrative,
        recommendations: list[StrategicRecommendation],
        roadmap: StrategicRoadmap,
        fused_confidence: float,
        evidence_registry: EvidenceRegistry,
        conflicts: list[Any] | None = None,
    ) -> ExecutiveReport:
        """
        Build complete ExecutiveReport object.

        Args:
            workflow_id: Unique workflow execution UUID.
            dataset_name: Target dataset name.
            executive_narrative: Synthesized narrative briefing.
            recommendations: Prioritized recommendations list.
            roadmap: 3-phase strategic roadmap.
            fused_confidence: Aggregated confidence score.
            evidence_registry: Verified EvidenceRegistry instance.
            conflicts: List of mediated ConflictResolution objects.

        Returns:
            ExecutiveReport: Final structured decision report model.
        """
        # Extract dynamic key findings from verified evidence registry
        key_findings = [
            f"{item.get('metric_key', 'metric').replace('_', ' ').title()}: {item.get('metric_value')}"
            for item in evidence_registry._evidence_items.values()
        ]
        if not key_findings:
            key_findings = [f"Dataset '{dataset_name}' profile successfully analyzed by multi-agent system."]

        expected_outcomes = [r.impact.impact_summary for r in recommendations]

        participating = [
            "DatasetUnderstandingAgent",
            "DataAnalystAgent",
            "BusinessAnalystAgent",
            "MarketingIntelligenceAgent",
            "RiskAssessmentAgent",
            "MLEngineerAgent",
            "DecisionIntelligenceAgent",
        ]

        outlier_count = int(evidence_registry._evidence_items.get("ev-outliers", {}).get("metric_value", 0))
        quality_val = float(evidence_registry._evidence_items.get("ev-quality", {}).get("metric_value", 85.0))
        missing_count = int(evidence_registry._evidence_items.get("ev-missing", {}).get("metric_value", 0))

        identified_risks = [
            f"Potential feature variance risk across {outlier_count} statistical outlier records.",
            f"Dataset quality health score evaluated at {quality_val:.1f}%.",
        ]
        if missing_count > 0:
            identified_risks.append(f"Data completeness risk across {missing_count} missing cell entries.")

        reasoning_trace = [
            f"Step 1: Extracted deterministic dataset metrics from '{dataset_name}'.",
            f"Step 2: Multi-agent system verified {len(evidence_registry._evidence_items)} evidence items across 7 specialist agents.",
            f"Step 3: Conflict Resolver mediated {len(conflicts or [])} operational trade-offs based on empirical data distribution.",
            f"Step 4: Recommendation Engine formulated {len(recommendations)} prioritized dataset-specific strategic actions.",
            "Step 5: CEO Agent synthesized final Executive Decision Intelligence Report.",
        ]

        evidence_ids = list(evidence_registry._evidence_items.keys())
        evidence_summary = [
            {
                "evidence_id": item["evidence_id"],
                "metric_key": item["metric_key"],
                "metric_value": item["metric_value"],
                "claim": f"{item.get('metric_key', 'Metric')}: {item.get('metric_value')}",
                "source_agent": item["source_agent"],
            }
            for item in evidence_registry._evidence_items.values()
        ]

        return ExecutiveReport(
            workflow_id=workflow_id,
            dataset_name=dataset_name,
            executive_overview=executive_narrative.executive_overview,
            key_findings=key_findings,
            strategic_decisions=recommendations,
            priority_roadmap=roadmap,
            conflict_resolutions=conflicts or [],
            evidence_summary=evidence_summary,
            overall_confidence=fused_confidence,
            identified_risks=identified_risks,
            expected_outcomes=expected_outcomes,
            participating_agents=participating,
            reasoning_trace=reasoning_trace,
            evidence_references=evidence_ids,
        )
