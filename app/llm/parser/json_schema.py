"""
Strict Pydantic JSON schemas for structured LLM response parsing.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, validator


class PriorityLevel(str, Enum):
    """Enumeration of valid recommendation priority levels."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class EvidenceReference(BaseModel):
    """Represents a citation to an empirical metric in the EvidenceRegistry."""

    claim: str = Field(..., description="The factual claim made in the text.")
    source_agent: str = Field(..., description="Agent or module that provided the metric.")
    metric_key: str = Field(..., description="Key identifier of the metric (e.g. sales_vs_promo_corr).")
    metric_value: Any = Field(..., description="Value of the metric in the source evidence.")


class ParsedRecommendation(BaseModel):
    """Represents a single structured strategic recommendation."""

    title: str = Field(..., min_length=3, description="Actionable recommendation title.")
    description: str = Field(..., min_length=10, description="Detailed strategic recommendation text.")
    expected_impact: str = Field(..., description="Quantified business impact statement.")
    priority: PriorityLevel = Field(default=PriorityLevel.HIGH, description="Priority classification.")
    owner: str = Field(default="DecisionIntelligenceAgent", description="Responsible agent owner.")
    supporting_evidence: str = Field(..., description="Citing metric or evidence reference.")


class ParsedExecutiveSummary(BaseModel):
    """Represents a structured executive summary output."""

    dataset_name: str = Field(..., description="Target dataset filename or identifier.")
    summary_narrative: str = Field(..., min_length=20, description="Executive narrative summary.")
    key_insights: list[str] = Field(default_factory=list, description="Bulleted key insights.")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Overall evidence confidence score (0.0 to 1.0).")
    recommendations: list[ParsedRecommendation] = Field(default_factory=list, description="Prioritized recommendations.")
    evidence_references: list[EvidenceReference] = Field(default_factory=list, description="Empirical evidence citations.")


class ParsedCEODecision(BaseModel):
    """Represents a complete structured CEO Decision Intelligence Report."""

    workflow_id: str = Field(..., description="Unique workflow execution UUID.")
    executive_summary: str = Field(..., min_length=20, description="Executive synthesis text.")
    recommendations: list[ParsedRecommendation] = Field(..., min_items=1, description="Strategic recommendations.")
    priority_matrix: dict[str, list[str]] = Field(default_factory=dict, description="2x2 Impact vs Effort matrix.")
    roadmap: dict[str, list[str]] = Field(default_factory=dict, description="3-phase implementation timeline.")
    overall_confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence rating.")
