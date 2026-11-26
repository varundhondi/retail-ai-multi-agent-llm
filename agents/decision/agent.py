"""
Decision Intelligence Agent.

Acts as the CEO of the multi-agent framework by reviewing
all validated agent outputs and producing executive-level
business recommendations.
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


class DecisionIntelligenceAgent(BaseAgent):
    """
    CEO Agent.

    Reviews outputs from all previous agents and generates
    strategic business decisions.
    """

    def __init__(self) -> None:

        super().__init__(
            agent_id="decision_agent",
            agent_name="DecisionIntelligenceAgent",
            description="Generates executive business decisions.",
            version="1.0.0",
        )

    def process(
        self,
        state: WorkflowState,
    ) -> AgentResult:

        start = time.time()

        findings = []
        recommendations = []
        evidence = []

        outputs = state.agent_outputs

        # ----------------------------------------------------
        # Collect Findings
        # ----------------------------------------------------

        total_findings = 0
        total_recommendations = 0
        confidence_scores: list[float] = []

        for res_item in outputs.values():
            if res_item is None:
                continue
            item_list = res_item if isinstance(res_item, list) else [res_item]
            for item in item_list:
                if hasattr(item, "payload") and isinstance(item.payload, dict):
                    payload = item.payload
                    f_list = payload.get("findings", [])
                    r_list = payload.get("recommendations", [])
                    e_list = payload.get("evidence", [])
                    c_score = item.confidence_score if item.confidence_score is not None else payload.get("confidence_score", 0.0)
                elif hasattr(item, "findings"):
                    f_list = getattr(item, "findings", [])
                    r_list = getattr(item, "recommendations", [])
                    e_list = getattr(item, "evidence", [])
                    c_score = getattr(item, "confidence_score", 0.0)
                elif isinstance(item, dict):
                    payload = item.get("payload", item)
                    f_list = payload.get("findings", [])
                    r_list = payload.get("recommendations", [])
                    e_list = payload.get("evidence", [])
                    c_score = item.get("confidence_score", payload.get("confidence_score", 0.0))
                else:
                    continue

                findings.extend(f_list)
                recommendations.extend(r_list)
                evidence.extend(e_list)
                total_findings += len(f_list)
                total_recommendations += len(r_list)
                if c_score is not None:
                    confidence_scores.append(float(c_score))

        findings.append(
            f"{len(outputs)} specialized agents participated in the analysis."
        )

        findings.append(
            f"{total_findings} analytical findings were consolidated."
        )

        findings.append(
            f"{total_recommendations} business recommendations were generated."
        )
        # ----------------------------------------------------
        # Executive Summary
        # ----------------------------------------------------

        executive_summary = (
            "The multi-agent framework completed a comprehensive "
            "business analysis by combining analytical, business, "
            "marketing, risk and machine learning perspectives."
        )

        findings.append(executive_summary)

        # ----------------------------------------------------
        # Strategic Business Recommendations
        # ----------------------------------------------------

        recommendations.append(
            Recommendation(
                title="Improve Data Governance",
                description=(
                    "Maintain high-quality business data through "
                    "continuous validation and monitoring."
                ),
                priority="High",
                expected_impact="Improves confidence in business decisions.",
            )
        )

        recommendations.append(
            Recommendation(
                title="Adopt Predictive Analytics",
                description=(
                    "Implement demand forecasting and sales prediction "
                    "models to support proactive decision making."
                ),
                priority="High",
                expected_impact="Better forecasting accuracy and planning.",
            )
        )

        recommendations.append(
            Recommendation(
                title="Strengthen Customer Intelligence",
                description=(
                    "Leverage customer segmentation and personalized "
                    "marketing strategies."
                ),
                priority="High",
                expected_impact="Higher customer engagement and revenue.",
            )
        )

        recommendations.append(
            Recommendation(
                title="Establish Executive KPI Dashboard",
                description=(
                    "Continuously monitor revenue, profit, inventory, "
                    "customer retention and operational KPIs."
                ),
                priority="Medium",
                expected_impact="Supports real-time executive decision making.",
            )
        )

        # ----------------------------------------------------
        # Confidence Aggregation
        # ----------------------------------------------------

        if confidence_scores:
            overall_confidence = round(
                sum(confidence_scores) / len(confidence_scores),
                3,
            )
        else:
            overall_confidence = 0.0

        # ----------------------------------------------------
        # Evidence
        # ----------------------------------------------------

        evidence.append(
            Evidence(
                title="Executive Decision",
                description=(
                    "Executive recommendations generated by combining "
                    "outputs from all participating agents."
                ),
                confidence=overall_confidence,
            )
        )

        # ----------------------------------------------------
        # Final Summary
        # ----------------------------------------------------

        summary = (
            "Decision Intelligence Agent consolidated "
            f"{len(outputs)} agent outputs into a unified "
            "executive business report."
        )

        return AgentResult(
            agent_name=self.agent_name,
            success=True,
            confidence_score=overall_confidence,
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            evidence=evidence,
            execution_time=round(
                time.time() - start,
                3,
            ),
        )