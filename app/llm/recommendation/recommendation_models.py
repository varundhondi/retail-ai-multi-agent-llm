"""
Pydantic data models for the Strategic Recommendation Engine.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from app.llm.parser.json_schema import PriorityLevel


class RiskLevel(str, Enum):
    """Enumeration of recommendation risk exposure levels."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class BusinessImpact(BaseModel):
    """Estimated business impact breakdown grounded in evidence."""

    revenue_impact: str = Field(..., description="Grounded revenue lift estimation.")
    cost_reduction: str = Field(default="N/A", description="Grounded cost optimization estimation.")
    customer_impact: str = Field(..., description="Customer retention/conversion impact statement.")
    operational_efficiency: str = Field(..., description="Store-level operational efficiency statement.")
    impact_summary: str = Field(..., description="Consolidated overall business impact summary.")


class StrategicRecommendation(BaseModel):
    """Single structured, evidence-backed strategic business recommendation."""

    recommendation_id: str = Field(..., description="Unique recommendation UUID/key.")
    title: str = Field(..., min_length=5, description="Actionable title.")
    description: str = Field(..., min_length=15, description="Detailed strategic recommendation description.")
    business_objective: str = Field(..., description="Core commercial objective.")
    impact: BusinessImpact = Field(..., description="Quantified business impact structure.")
    priority: PriorityLevel = Field(default=PriorityLevel.HIGH, description="Priority classification.")
    responsible_agent: str = Field(..., description="Agent or module that proposed the recommendation.")
    supporting_evidence_ids: list[str] = Field(..., min_items=1, description="Citations to verified EvidenceRegistry IDs.")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Evidence confidence rating.")
    risk_level: RiskLevel = Field(default=RiskLevel.LOW, description="Operational risk level.")
    reasoning_trace: list[str] = Field(default_factory=list, description="Traceable reasoning steps.")


class RecommendationSet(BaseModel):
    """Set of prioritized strategic recommendations."""

    dataset_name: str = Field(..., description="Target dataset name.")
    recommendations: list[StrategicRecommendation] = Field(default_factory=list, description="List of validated recommendations.")
    total_count: int = Field(default=0, ge=0, description="Total recommendation count.")
    average_confidence: float = Field(default=0.95, ge=0.0, le=1.0, description="Average confidence score.")
