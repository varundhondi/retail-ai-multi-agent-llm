"""
Pydantic data models for structured narrative generation outputs.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class BaseNarrative(BaseModel):
    """Base class for all domain narrative outputs."""

    domain: str = Field(..., description="Business or technical domain key.")
    narrative_text: str = Field(..., min_length=10, description="Generated explanatory narrative text.")
    evidence_citations: list[dict[str, Any]] = Field(default_factory=list, description="Citations to verified evidence items.")
    confidence_score: float = Field(default=0.95, ge=0.0, le=1.0, description="Evidence confidence rating.")


class AnalyticsExplanationNarrative(BaseNarrative):
    """Structured narrative output for statistical analytics explanations."""

    descriptive_summary: str = Field(..., description="Explanation of central tendencies and variances.")
    correlation_summary: str = Field(..., description="Explanation of feature correlations.")
    outlier_summary: str = Field(..., description="Explanation of IQR outliers and anomalies.")
    data_quality_summary: str = Field(..., description="Explanation of data completeness and schema health.")


class BusinessInsightNarrative(BaseNarrative):
    """Structured narrative output for business unit economics insights (NO recommendations)."""

    revenue_implications: str = Field(..., description="Explanation of revenue drivers and sales multipliers.")
    operational_impact: str = Field(..., description="Explanation of store-level operational performance.")
    unit_economics: str = Field(..., description="Explanation of profit margin and cost structures.")


class MarketingInsightNarrative(BaseNarrative):
    """Structured narrative output for marketing campaign intelligence (NO recommendations)."""

    campaign_performance: str = Field(..., description="Explanation of promotional response lift.")
    customer_segmentation: str = Field(..., description="Explanation of shopper cohort behaviors.")
    growth_opportunities: str = Field(..., description="Explanation of identified marketing growth channels.")


class RiskReasoningNarrative(BaseNarrative):
    """Structured narrative output for operational risk assessment (NO recommendations)."""

    risk_exposures: str = Field(..., description="Explanation of margin volatility and stockout threats.")
    uncertainty_analysis: str = Field(..., description="Explanation of low-demand downside risk bounds.")
    anomaly_findings: str = Field(..., description="Explanation of detected operational anomalies.")


class ExecutiveSummaryNarrative(BaseNarrative):
    """Structured executive briefing synthesizing all domain narratives (NO recommendations)."""

    dataset_name: str = Field(..., description="Target dataset name.")
    executive_overview: str = Field(..., description="High-level briefing narrative for executive leadership.")
    analytics_narrative: AnalyticsExplanationNarrative = Field(..., description="Statistical explanation narrative.")
    business_narrative: BusinessInsightNarrative = Field(..., description="Business unit economics narrative.")
    marketing_narrative: MarketingInsightNarrative = Field(..., description="Marketing intelligence narrative.")
    risk_narrative: RiskReasoningNarrative = Field(..., description="Risk assessment narrative.")
