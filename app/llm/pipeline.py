"""
Pipeline definition and stage contracts for the LLM Intelligence Layer.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Callable, NamedTuple, Type


class LLMPipelineStage(str, Enum):
    """Enumeration of ordered reasoning pipeline stages."""

    ANALYTICS_EXPLANATION = "analytics_explanation"
    BUSINESS_INSIGHTS = "business_insights"
    STRATEGIC_RECOMMENDATIONS = "strategic_recommendations"
    EXECUTIVE_SUMMARY = "executive_summary"
    CEO_DECISION = "ceo_decision"


class StageDefinition(NamedTuple):
    """Definition metadata for a pipeline stage."""

    stage: LLMPipelineStage
    template_name: str
    timeout_seconds: float
    description: str


# Ordered pipeline stage definitions
DEFAULT_PIPELINE_STAGES: list[StageDefinition] = [
    StageDefinition(
        stage=LLMPipelineStage.ANALYTICS_EXPLANATION,
        template_name="analytics_explanation",
        timeout_seconds=30.0,
        description="Explain raw statistical metrics in plain executive language.",
    ),
    StageDefinition(
        stage=LLMPipelineStage.BUSINESS_INSIGHTS,
        template_name="business_insights",
        timeout_seconds=30.0,
        description="Translate statistical explanations into unit-economic business insights.",
    ),
    StageDefinition(
        stage=LLMPipelineStage.STRATEGIC_RECOMMENDATIONS,
        template_name="strategic_recommendations",
        timeout_seconds=30.0,
        description="Formulate prioritized, evidence-grounded strategic recommendations.",
    ),
    StageDefinition(
        stage=LLMPipelineStage.EXECUTIVE_SUMMARY,
        template_name="executive_summary",
        timeout_seconds=30.0,
        description="Synthesize high-level C-suite executive briefing narrative.",
    ),
    StageDefinition(
        stage=LLMPipelineStage.CEO_DECISION,
        template_name="ceo_decision",
        timeout_seconds=30.0,
        description="Synthesize final CEO Decision Intelligence Report and execution roadmap.",
    ),
]
