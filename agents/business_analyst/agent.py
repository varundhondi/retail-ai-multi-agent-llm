"""
Business Analyst Agent.

Interprets analytical findings from a business perspective
and generates business-focused insights and recommendations.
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


class BusinessAnalystAgent(BaseAgent):
    """
    Converts analytical findings into business insights.
    """

    def __init__(self) -> None:
        super().__init__(
            agent_id="business_analyst_agent",
            agent_name="BusinessAnalystAgent",
            description="Analyzes business performance using outputs from previous agents.",
            version="1.0.0",
        )

    def process(self, state: WorkflowState) -> AgentResult:

        start = time.time()

        findings = []
        recommendations = []
        evidence = []

        analytics = state.analytics_report

        data_result = state.agent_outputs.get("DataAnalystAgent")

        # -----------------------------
        # Data Quality
        # -----------------------------

        quality = analytics.analyzer_results.get(
            "data_quality",
            {}
        )

        score = (
            quality.get("summary", {})
            .get("overall_dataset_health_score")
        )

        if score is not None:

            if score >= 80:

                findings.append(
                    "Business data quality is sufficient for reliable decision making."
                )

            else:

                findings.append(
                    "Business decisions should be made cautiously because of data quality limitations."
                )

        # -----------------------------
        # Previous Agent Findings
        # -----------------------------

        if data_result:
            if isinstance(data_result, list):
                for item in data_result:
                    payload = getattr(item, "payload", item if isinstance(item, dict) else {})
                    item_findings = payload.get("findings", getattr(item, "findings", []))
                    findings.extend(item_findings)
            elif hasattr(data_result, "findings"):
                findings.extend(data_result.findings)

            evidence.append(
                Evidence(
                    title="Data Analyst Findings",
                    description="Business analysis built upon validated analytical findings.",
                    confidence=0.95,
                )
            )

        # -----------------------------
        # Dynamic Recommendations based on actual schema
        # -----------------------------
        cols = []
        if analytics and hasattr(analytics, "summary"):
            cols = analytics.summary.get("column_names", [])

        if cols:
            top_cols = ", ".join(cols[:3])
            recommendations.append(
                Recommendation(
                    title=f"Optimize Strategy for Primary Features ({top_cols})",
                    description=f"Focus strategic planning on high-impact columns ({top_cols}) identified in dataset schema.",
                    priority="High",
                    expected_impact="Improves targeted business decision quality based on actual schema.",
                )
            )

        recommendations.append(
            Recommendation(
                title="Monitor Feature Performance Metrics",
                description="Track empirical variance and correlation trends across all parsed dataset attributes.",
                priority="Medium",
                expected_impact="Supports continuous analytical and operational optimization.",
            )
        )

        return AgentResult(
            agent_name=self.agent_name,
            success=True,
            confidence_score=0.92,
            summary="Business analysis completed successfully.",
            findings=findings,
            recommendations=recommendations,
            evidence=evidence,
            execution_time=round(time.time() - start, 3),
        )