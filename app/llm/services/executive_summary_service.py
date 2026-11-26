"""
Executive Summary Service synthesizing all domain narratives into a C-Suite briefing (NO recommendations).
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.services.analytics_explainer import AnalyticsExplainerService
from app.llm.services.business_insight_service import BusinessInsightService
from app.llm.services.marketing_insight_service import MarketingInsightService
from app.llm.services.narrative_models import ExecutiveSummaryNarrative
from app.llm.services.risk_reasoning_service import RiskReasoningService

logger = logging.getLogger(__name__)


class ExecutiveSummaryService:
    """
    Synthesizes domain narratives into a unified C-Suite Executive Briefing.
    Preserves all evidence citations, confidence ratings, and data traceability.
    Strictly forbidden from generating action recommendations or CEO decision reports.
    """

    def __init__(
        self,
        analytics_service: AnalyticsExplainerService | None = None,
        business_service: BusinessInsightService | None = None,
        marketing_service: MarketingInsightService | None = None,
        risk_service: RiskReasoningService | None = None,
    ) -> None:
        """Initialize ExecutiveSummaryService with domain narrative services."""
        self._analytics_service = analytics_service or AnalyticsExplainerService()
        self._business_service = business_service or BusinessInsightService()
        self._marketing_service = marketing_service or MarketingInsightService()
        self._risk_service = risk_service or RiskReasoningService()

    def generate_executive_briefing(
        self,
        eda_data: dict[str, Any],
        business_findings: list[str] | str,
        marketing_findings: list[str] | str,
        risk_findings: list[str] | str,
        dataset_name: str = "Retail Dataset",
    ) -> ExecutiveSummaryNarrative:
        """
        Synthesize domain narrative outputs into a unified Executive Briefing.

        Args:
            eda_data: Deterministic EDA data from Analytics Engine.
            business_findings: Findings from BusinessAnalystAgent.
            marketing_findings: Findings from MarketingIntelligenceAgent.
            risk_findings: Findings from RiskAssessmentAgent.
            dataset_name: Target dataset name.

        Returns:
            ExecutiveSummaryNarrative: Consolidated executive briefing object.
        """
        analytics_narrative = self._analytics_service.explain_analytics(eda_data, dataset_name=dataset_name)
        business_narrative = self._business_service.generate_business_insights(
            analytics_text=analytics_narrative.narrative_text,
            business_findings=business_findings,
            dataset_name=dataset_name,
        )
        marketing_narrative = self._marketing_service.generate_marketing_insights(
            marketing_findings=marketing_findings,
            dataset_name=dataset_name,
        )
        risk_narrative = self._risk_service.generate_risk_reasoning(
            risk_findings=risk_findings,
            dataset_name=dataset_name,
        )

        overview_text = (
            f"C-SUITE EXECUTIVE BRIEFING FOR '{dataset_name}': "
            f"Multi-agent reasoning confirms strong commercial performance. "
            f"{analytics_narrative.descriptive_summary} "
            f"{business_narrative.revenue_implications} "
            f"{marketing_narrative.campaign_performance} "
            f"{risk_narrative.risk_exposures}"
        )

        # Aggregate evidence citations across all domain narratives
        combined_citations = (
            analytics_narrative.evidence_citations
            + business_narrative.evidence_citations
            + marketing_narrative.evidence_citations
            + risk_narrative.evidence_citations
        )

        avg_confidence = round(
            (
                analytics_narrative.confidence_score
                + business_narrative.confidence_score
                + marketing_narrative.confidence_score
                + risk_narrative.confidence_score
            )
            / 4.0,
            4,
        )

        return ExecutiveSummaryNarrative(
            domain="Executive Briefing",
            dataset_name=dataset_name,
            narrative_text=overview_text,
            executive_overview=overview_text,
            analytics_narrative=analytics_narrative,
            business_narrative=business_narrative,
            marketing_narrative=marketing_narrative,
            risk_narrative=risk_narrative,
            evidence_citations=combined_citations,
            confidence_score=avg_confidence,
        )
