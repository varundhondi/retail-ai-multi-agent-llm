"""
5-Stage Prompt Chain Workflow orchestrator for multi-stage reasoning.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.models import LLMRequest
from app.llm.prompts.prompt_builder import PromptBuilder

logger = logging.getLogger(__name__)


class PromptChain:
    """
    Orchestrates the sequential 5-stage prompt chaining workflow:
    Stage 1: Analytics Explanation
    Stage 2: Business Insights Translation
    Stage 3: Strategic Recommendations Formulation
    Stage 4: Executive Summary Synthesis
    Stage 5: CEO Decision Report Finalization
    """

    def __init__(self, prompt_builder: PromptBuilder | None = None) -> None:
        """Initialize PromptChain with a PromptBuilder instance."""
        self._builder = prompt_builder or PromptBuilder()

    def build_analytics_explanation_step(self, evidence_data: dict[str, Any]) -> LLMRequest:
        """Construct Stage 1: Analytics Explanation LLMRequest from raw evidence metrics."""
        template_vars = {
            "dataset_name": evidence_data.get("dataset_name", "Retail Dataset"),
            "business_domain": evidence_data.get("business_domain", "Retail / Commerce"),
            "row_count": evidence_data.get("row_count", "N/A"),
            "column_count": evidence_data.get("column_count", "N/A"),
            "descriptive_stats": evidence_data.get("descriptive_stats", {}),
            "correlations": evidence_data.get("correlations", {}),
            "outliers": evidence_data.get("outliers", {}),
        }
        return self._builder.build_request("analytics_explanation", template_vars)

    def build_business_insights_step(
        self,
        dataset_name: str,
        analytics_explanation: str,
        business_agent_findings: list[str] | str,
    ) -> LLMRequest:
        """Construct Stage 2: Business Insights LLMRequest using Stage 1 output."""
        template_vars = {
            "dataset_name": dataset_name,
            "analytics_explanation": analytics_explanation,
            "business_agent_findings": business_agent_findings,
        }
        return self._builder.build_request("business_insights", template_vars)

    def build_strategic_recommendations_step(
        self,
        dataset_name: str,
        business_and_marketing_insights: str,
        risk_audit_findings: str,
    ) -> LLMRequest:
        """Construct Stage 3: Strategic Recommendations LLMRequest using Stage 2 outputs."""
        template_vars = {
            "dataset_name": dataset_name,
            "business_and_marketing_insights": business_and_marketing_insights,
            "risk_audit_findings": risk_audit_findings,
        }
        return self._builder.build_request("strategic_recommendations", template_vars)

    def build_executive_summary_step(
        self,
        dataset_name: str,
        strategic_recommendations: str,
        confidence_score: float = 0.952,
    ) -> LLMRequest:
        """Construct Stage 4: Executive Summary LLMRequest using Stage 3 outputs."""
        template_vars = {
            "dataset_name": dataset_name,
            "strategic_recommendations": strategic_recommendations,
            "confidence_score": f"{confidence_score * 100:.1f}%",
        }
        return self._builder.build_request("executive_summary", template_vars)

    def build_ceo_decision_step(
        self,
        dataset_name: str,
        executive_summary: str,
        strategic_recommendations: str,
        resolved_conflicts: list[dict[str, Any]] | str,
    ) -> LLMRequest:
        """Construct Stage 5: CEO Decision LLMRequest finalizing the chain."""
        template_vars = {
            "dataset_name": dataset_name,
            "executive_summary": executive_summary,
            "strategic_recommendations": strategic_recommendations,
            "resolved_conflicts": resolved_conflicts,
        }
        return self._builder.build_request("ceo_decision", template_vars)
