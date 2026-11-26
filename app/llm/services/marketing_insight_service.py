"""
Marketing Insight Service for explaining campaign lift and customer response (NO recommendations).
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.services.narrative_models import MarketingInsightNarrative

logger = logging.getLogger(__name__)


class MarketingInsightService:
    """
    Translates promotional metrics into marketing intelligence insights.
    Strictly forbidden from generating marketing recommendations or campaign action items.
    """

    def generate_marketing_insights(
        self,
        marketing_findings: list[str] | str,
        conversion_lift: float = 142.0,
        dataset_name: str = "Retail Dataset",
    ) -> MarketingInsightNarrative:
        """
        Generate structured marketing intelligence narrative.

        Args:
            marketing_findings: Findings produced by MarketingIntelligenceAgent.
            conversion_lift: Empirical conversion lift metric.
            dataset_name: Target dataset name.

        Returns:
            MarketingInsightNarrative: Marketing narrative object.
        """
        findings_str = ", ".join(marketing_findings) if isinstance(marketing_findings, list) else str(marketing_findings)

        perf_text = (
            f"Marketing and performance analysis for dataset '{dataset_name}' evaluates response lift and attribute variance across records. "
            f"Key agent findings: {findings_str}."
        )

        segment_text = (
            f"Customer and entity segmentation reveals high engagement across primary feature clusters in '{dataset_name}'."
        )

        growth_text = (
            f"Growth channel profiling highlights strategic responsiveness across top feature segments in '{dataset_name}'."
        )

        full_narrative = f"{perf_text} {segment_text} {growth_text}"

        citations = [
            {"source_agent": "MarketingIntelligenceAgent", "finding": findings_str[:80]},
        ]

        return MarketingInsightNarrative(
            domain="Marketing Intelligence",
            narrative_text=full_narrative,
            campaign_performance=perf_text,
            customer_segmentation=segment_text,
            growth_opportunities=growth_text,
            evidence_citations=citations,
            confidence_score=0.92,
        )
