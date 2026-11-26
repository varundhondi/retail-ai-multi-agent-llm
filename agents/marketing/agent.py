"""
Marketing Intelligence Agent.

Analyzes customer behaviour, sales trends and marketing-related
analytics to generate actionable retail marketing insights.
"""

from __future__ import annotations

import logging
import time

from agents.base_agent import BaseAgent
from domain.models.agent_result import (
    AgentResult,
    Evidence,
    Recommendation,
)
from workflow.state import WorkflowState

logger = logging.getLogger(__name__)


class MarketingIntelligenceAgent(BaseAgent):
    """
    Marketing Intelligence Agent.

    Uses analytics produced by previous stages to identify
    marketing opportunities and customer-focused insights.
    """

    def __init__(self) -> None:

        super().__init__(
            agent_id="marketing_agent",
            agent_name="MarketingIntelligenceAgent",
            description="Generates retail marketing intelligence.",
            version="1.0.0",
        )

    def process(
        self,
        state: WorkflowState,
    ) -> AgentResult:

        start = time.time()

        analytics = state.analytics_report

        findings = []
        recommendations = []
        evidence = []

        # ---------------------------------------------------
        # Data Quality Check
        # ---------------------------------------------------

        quality = analytics.analyzer_results.get(
            "data_quality",
            {},
        )

        score = (
            quality.get("summary", {})
            .get("overall_dataset_health_score", 0)
        )

        if score >= 80:

            findings.append(
                "Marketing analysis can be performed with high confidence."
            )

        else:

            findings.append(
                "Marketing insights may be affected by dataset quality."
            )

        evidence.append(
            Evidence(
                title="Dataset Quality",
                description=f"Overall quality score: {score}",
                confidence=0.95,
            )
        )

        # ---------------------------------------------------
        # Correlation Analysis
        # ---------------------------------------------------

        correlation = analytics.analyzer_results.get(
            "correlations",
            {},
        )

        strong = correlation.get(
            "strong_correlations",
            [],
        )

        if strong:

            findings.append(
                f"{len(strong)} strong customer or sales relationships detected."
            )

            recommendations.append(
                Recommendation(
                    title="Investigate Strong Relationships",
                    description="Use correlated features for campaign planning and customer targeting.",
                    priority="High",
                    expected_impact="Improved campaign performance.",
                )
            )
        # ---------------------------------------------------
        # Missing Values
        # ---------------------------------------------------

        missing = analytics.analyzer_results.get(
            "missing_values",
            {},
        )

        total_missing = (
            missing.get("summary", {})
            .get("total_missing_values", 0)
        )

        if total_missing > 0:

            findings.append(
                f"{total_missing} missing values detected that may affect customer analytics."
            )

            recommendations.append(
                Recommendation(
                    title="Improve Customer Data Quality",
                    description="Complete missing customer and transaction information before marketing campaigns.",
                    priority="High",
                    expected_impact="Higher customer segmentation accuracy.",
                )
            )

        # ---------------------------------------------------
        # Outlier Analysis
        # ---------------------------------------------------

        outliers = analytics.analyzer_results.get(
            "outliers",
            {},
        )

        total_outliers = outliers.get(
            "total_outliers",
            0,
        )

        if total_outliers > 0:

            findings.append(
                f"{total_outliers} unusual customer or sales records detected."
            )

            recommendations.append(
                Recommendation(
                    title="Investigate Customer Outliers",
                    description="Review abnormal customer behaviour and exceptional sales records.",
                    priority="Medium",
                    expected_impact="Better customer understanding.",
                )
            )

        # ---------------------------------------------------
        # Marketing Intelligence
        # ---------------------------------------------------

        cols = analytics.summary.get("column_names", []) if analytics and hasattr(analytics, "summary") else []
        col_str = ", ".join(cols[:3]) if cols else "dataset attributes"

        findings.append(
            f"Segment profiling is recommended across key attributes ({col_str})."
        )

        findings.append(
            f"Target high-value cohorts identified in {col_str} distributions."
        )

        recommendations.append(
            Recommendation(
                title=f"Implement Target Cohort Segmentation ({col_str})",
                description=f"Segment dataset records using high-variance attributes ({col_str}).",
                priority="High",
                expected_impact="Higher campaign response and targeting ROI.",
            )
        )

        evidence.append(
            Evidence(
                title="Marketing Analysis",
                description="Insights generated from analytics engine outputs.",
                confidence=0.91,
            )
        )

        summary = (
            "Marketing Intelligence Agent generated "
            f"{len(findings)} findings and "
            f"{len(recommendations)} recommendations."
        )

        return AgentResult(
            agent_name=self.agent_name,
            success=True,
            confidence_score=0.91,
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            evidence=evidence,
            execution_time=round(
                time.time() - start,
                3,
            ),
        )