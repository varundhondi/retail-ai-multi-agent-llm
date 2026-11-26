"""
Narrative generation services subpackage for the LLM Intelligence Layer.
"""

from __future__ import annotations

from app.llm.services.analytics_explainer import AnalyticsExplainerService
from app.llm.services.business_insight_service import BusinessInsightService
from app.llm.services.executive_summary_service import ExecutiveSummaryService
from app.llm.services.marketing_insight_service import MarketingInsightService
from app.llm.services.narrative_models import (
    AnalyticsExplanationNarrative,
    BaseNarrative,
    BusinessInsightNarrative,
    ExecutiveSummaryNarrative,
    MarketingInsightNarrative,
    RiskReasoningNarrative,
)
from app.llm.services.risk_reasoning_service import RiskReasoningService

__all__ = [
    "BaseNarrative",
    "AnalyticsExplanationNarrative",
    "BusinessInsightNarrative",
    "MarketingInsightNarrative",
    "RiskReasoningNarrative",
    "ExecutiveSummaryNarrative",
    "AnalyticsExplainerService",
    "BusinessInsightService",
    "MarketingInsightService",
    "RiskReasoningService",
    "ExecutiveSummaryService",
]
