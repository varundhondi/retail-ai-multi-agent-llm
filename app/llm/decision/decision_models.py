"""
Pydantic models for Decision Intelligence Synthesis & CEO Decision Layer.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.llm.recommendation.recommendation_models import StrategicRecommendation


class ConflictResolution(BaseModel):
    """Documented resolution of trade-offs or competing agent recommendations."""

    topic: str = Field(..., description="Subject of conflict (e.g. Discount Rate Negotiation).")
    marketing_proposal: str = Field(..., description="Marketing or growth agent proposal.")
    risk_objection: str = Field(..., description="Risk or finance agent objection.")
    ceo_resolution: str = Field(..., description="Final mediated CEO decision resolution.")
    winning_evidence_id: str = Field(..., description="Evidence ID supporting the resolution.")
    reasoning: str = Field(..., description="Explainable justification for the decision.")


class StrategicRoadmap(BaseModel):
    """3-Phase strategic implementation roadmap."""

    phase_1_immediate: list[str] = Field(default_factory=list, description="Phase 1: Days 1-30 Immediate Quick Wins.")
    phase_2_scaling: list[str] = Field(default_factory=list, description="Phase 2: Days 31-90 Operational Scaling.")
    phase_3_transformation: list[str] = Field(default_factory=list, description="Phase 3: Days 91-180 Enterprise Transformation.")


class DecisionSummary(BaseModel):
    """Executive decision summary structure."""

    overview: str = Field(..., description="Strategic executive overview narrative.")
    key_decisions: list[str] = Field(default_factory=list, description="Primary strategic decisions made.")
    expected_outcomes: list[str] = Field(default_factory=list, description="Projected business outcomes.")


class CEODecision(BaseModel):
    """CEO Decision Intelligence synthesis model."""

    workflow_id: str = Field(..., description="Unique workflow execution ID.")
    dataset_name: str = Field(..., description="Target dataset name.")
    decision_summary: DecisionSummary = Field(..., description="Decision summary structure.")
    roadmap: StrategicRoadmap = Field(..., description="3-Phase implementation roadmap.")
    conflict_resolutions: list[ConflictResolution] = Field(default_factory=list, description="Mediated conflicts.")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Fused evidence confidence score.")


class ExecutiveReport(BaseModel):
    """Final, comprehensive Executive Decision Intelligence Report."""

    workflow_id: str = Field(..., description="Unique workflow execution ID.")
    dataset_name: str = Field(..., description="Target dataset name.")
    executive_overview: str = Field(..., description="Executive narrative summary.")
    key_findings: list[str] = Field(default_factory=list, description="Bulleted key analytical findings.")
    strategic_decisions: list[StrategicRecommendation] = Field(default_factory=list, description="Prioritized recommendations.")
    priority_roadmap: StrategicRoadmap = Field(..., description="Implementation roadmap.")
    conflict_resolutions: list[ConflictResolution] = Field(default_factory=list, description="Mediated agent conflicts.")
    evidence_summary: list[dict[str, Any]] = Field(default_factory=list, description="Summary of supporting evidence.")
    overall_confidence: float = Field(..., ge=0.0, le=1.0, description="Fused confidence rating.")
    identified_risks: list[str] = Field(default_factory=list, description="Key operational risk exposures.")
    expected_outcomes: list[str] = Field(default_factory=list, description="Quantified business outcomes.")
    participating_agents: list[str] = Field(default_factory=list, description="List of contributing agent names.")
    reasoning_trace: list[str] = Field(default_factory=list, description="Complete explainability trace.")
    evidence_references: list[str] = Field(default_factory=list, description="Citations to verified EvidenceRegistry IDs.")
