"""
Risk Assessment Agent.

Identifies operational, financial and analytical risks from
the Analytics Engine outputs.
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


class RiskAssessmentAgent(BaseAgent):
    """
    Risk Assessment Agent.

    Evaluates business risks using outputs from the Analytics Engine.
    """

    def __init__(self) -> None:

        super().__init__(
            agent_id="risk_agent",
            agent_name="RiskAssessmentAgent",
            description="Identifies business and operational risks.",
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
        # Data Quality Risk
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
                "Low operational risk due to high-quality business data."
            )

        elif score >= 60:

            findings.append(
                "Moderate data quality risk detected."
            )

        else:

            findings.append(
                "High business risk caused by poor data quality."
            )

            recommendations.append(
                Recommendation(
                    title="Improve Data Quality",
                    description="Resolve data quality issues before making strategic decisions.",
                    priority="High",
                    expected_impact="Reduce decision-making risk.",
                )
            )

        evidence.append(
            Evidence(
                title="Dataset Health",
                description=f"Overall dataset health score: {score}",
                confidence=0.95,
            )
        )

        # ---------------------------------------------------
        # Missing Value Risk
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
                f"{total_missing} missing values may reduce analytical reliability."
            )

            recommendations.append(
                Recommendation(
                    title="Handle Missing Records",
                    description="Clean or impute missing business records.",
                    priority="High",
                    expected_impact="Increase confidence in business analytics.",
                )
            )
        # ---------------------------------------------------
        # Correlation Risk
        # ---------------------------------------------------

        correlation = analytics.analyzer_results.get(
            "correlations",
            {},
        )

        strong = correlation.get(
            "strong_correlations",
            [],
        )

        if len(strong) > 10:

            findings.append(
                "High feature dependency detected. Business decisions may rely on strongly correlated variables."
            )

            recommendations.append(
                Recommendation(
                    title="Review Feature Dependency",
                    description="Investigate highly correlated business variables before predictive modelling.",
                    priority="Medium",
                    expected_impact="Reduce multicollinearity risk.",
                )
            )

        # ---------------------------------------------------
        # Outlier Risk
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
                f"{total_outliers} abnormal business records detected."
            )

            recommendations.append(
                Recommendation(
                    title="Investigate Outliers",
                    description="Review unusual sales, revenue and inventory records.",
                    priority="Medium",
                    expected_impact="Reduce operational anomalies.",
                )
            )

        # ---------------------------------------------------
        # Retail Business Risks
        # ---------------------------------------------------

        cols = analytics.summary.get("column_names", []) if analytics and hasattr(analytics, "summary") else []
        col_str = ", ".join(cols[:3]) if cols else "dataset numerical features"

        findings.append(
            f"Monitor distribution variance continuously across primary features ({col_str})."
        )

        findings.append(
            f"Establish variance monitoring thresholds for feature columns ({col_str}) to detect operational anomalies."
        )

        recommendations.append(
            Recommendation(
                title=f"Feature Distribution Monitoring ({col_str})",
                description=f"Monitor numerical feature variance and outliers across attributes ({col_str}).",
                priority="High",
                expected_impact="Prevent operational downside risk from unmonitored variance.",
            )
        )

        evidence.append(
            Evidence(
                title="Risk Assessment",
                description="Business risks identified from analytical outputs.",
                confidence=0.92,
            )
        )

        summary = (
            "Risk Assessment Agent identified "
            f"{len(findings)} findings and "
            f"{len(recommendations)} recommendations."
        )

        return AgentResult(
            agent_name=self.agent_name,
            success=True,
            confidence_score=0.92,
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            evidence=evidence,
            execution_time=round(
                time.time() - start,
                3,
            ),
        )