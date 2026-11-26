"""Framework-neutral shared state models for multi-agent workflows."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Annotated, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator

from domain.models.analytics_models import AnalyticsReport
from domain.models.dataset_profile_models import DatasetProfile
from domain.models.dataset_validation_models import DatasetValidationReport


ConfidenceScore = Annotated[float, Field(ge=0.0, le=1.0)]


class AgentOutput(BaseModel):
    """A structured result produced by one workflow agent."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    output_id: UUID = Field(default_factory=uuid4, description="Unique identifier for this agent output.")
    agent_name: str = Field(..., min_length=1, description="Name of the agent that produced the output.")
    payload: dict[str, Any] = Field(default_factory=dict, description="Structured agent result available to other agents.")
    confidence_score: ConfidenceScore | None = Field(
        default=None,
        description="Optional confidence assigned by the producing agent, from 0.0 to 1.0.",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp at which the agent output was created.",
    )


class SharedObservation(BaseModel):
    """A provenance-preserving observation shared between workflow agents."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    observation_id: UUID = Field(default_factory=uuid4, description="Unique identifier for the observation.")
    source_agent: str = Field(..., min_length=1, description="Agent that recorded the observation.")
    observation: str = Field(..., min_length=1, description="Human-readable observation or finding.")
    category: str | None = Field(default=None, description="Optional category used to organize the observation.")
    confidence_score: ConfidenceScore | None = Field(
        default=None,
        description="Optional confidence in the observation, from 0.0 to 1.0.",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp at which the observation was recorded.",
    )


class ExecutionHistoryEntry(BaseModel):
    """An immutable audit record for an agent or workflow execution event."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    event_id: UUID = Field(default_factory=uuid4, description="Unique identifier for the execution event.")
    component_name: str = Field(..., min_length=1, description="Agent or workflow component associated with the event.")
    status: Literal["started", "completed", "failed", "skipped"] = Field(
        ..., description="Lifecycle status represented by this event."
    )
    message: str | None = Field(default=None, description="Optional contextual message for the event.")
    duration_seconds: float | None = Field(
        default=None, ge=0.0, description="Optional elapsed duration of the completed activity."
    )
    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp at which the event occurred.",
    )


class WorkflowError(BaseModel):
    """A non-fatal error recorded during shared workflow execution."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    error_id: UUID = Field(default_factory=uuid4, description="Unique identifier for the workflow error.")
    component_name: str = Field(..., min_length=1, description="Agent or component that encountered the error.")
    error_type: str = Field(..., min_length=1, description="Exception type or machine-readable error category.")
    message: str = Field(..., min_length=1, description="Human-readable error detail.")
    recoverable: bool = Field(default=True, description="Whether remaining workflow processing may continue.")
    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp at which the error was recorded.",
    )


class FinalRecommendation(BaseModel):
    """A traceable recommendation produced by the multi-agent workflow."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    recommendation_id: UUID = Field(default_factory=uuid4, description="Unique identifier for the recommendation.")
    recommendation: str = Field(..., min_length=1, description="Recommended business or analytical action.")
    rationale: str | None = Field(default=None, description="Optional evidence-based rationale for the recommendation.")
    source_agents: list[str] = Field(
        default_factory=list,
        description="Agents whose findings informed the recommendation.",
    )
    priority: Literal["low", "medium", "high", "critical"] = Field(
        default="medium", description="Priority assigned to the recommendation."
    )
    confidence_score: ConfidenceScore | None = Field(
        default=None,
        description="Optional confidence in the recommendation, from 0.0 to 1.0.",
    )

    @field_validator("source_agents")
    @classmethod
    def validate_source_agents(cls, source_agents: list[str]) -> list[str]:
        """Reject duplicate source-agent names while preserving order."""
        if len(source_agents) != len(set(source_agents)):
            raise ValueError("source_agents must not contain duplicate names.")
        return source_agents


class WorkflowState(BaseModel):
    """Central mutable state shared by all agents in the decision workflow.

    The state is independent of orchestration libraries. Agents may read the
    typed reports and append their own outputs, observations, history records,
    errors, and recommendations through the validated model fields.
    """

    model_config = ConfigDict(validate_assignment=True, extra="forbid", str_strip_whitespace=True)

    workflow_id: UUID = Field(default_factory=uuid4, description="Unique identifier for the workflow execution.")
    dataset_metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Dataset identity, storage, upload, and source metadata shared by agents.",
    )
    dataset_profile: DatasetProfile | None = Field(
        default=None,
        description="Dataset understanding profile produced by the dataset understanding agent.",
    )
    validation_report: DatasetValidationReport | None = Field(
        default=None,
        description="Dataset validation report produced before analytical processing.",
    )
    analytics_report: AnalyticsReport | None = Field(
        default=None,
        description="Unified analytics report produced by the analytics engine.",
    )
    active_agents: list[str] = Field(
        default_factory=list,
        description="Names of agents currently assigned to the workflow.",
    )
    agent_outputs: dict[str, list[AgentOutput]] = Field(
        default_factory=dict,
        description="Agent outputs grouped by producing agent name in creation order.",
    )
    shared_observations: list[SharedObservation] = Field(
        default_factory=list,
        description="Evidence and findings available to every workflow agent.",
    )
    confidence_scores: dict[str, ConfidenceScore] = Field(
        default_factory=dict,
        description="Named confidence scores shared across agents, each from 0.0 to 1.0.",
    )
    execution_history: list[ExecutionHistoryEntry] = Field(
        default_factory=list,
        description="Chronological audit trail of workflow and agent events.",
    )
    errors: list[WorkflowError] = Field(
        default_factory=list,
        description="Errors captured during execution without discarding available state.",
    )
    final_recommendations: list[FinalRecommendation] = Field(
        default_factory=list,
        description="Prioritized final recommendations produced by the workflow.",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp at which the shared workflow state was created.",
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp of the most recent state update by its owner.",
    )

    @field_validator("active_agents")
    @classmethod
    def validate_active_agents(cls, active_agents: list[str]) -> list[str]:
        """Reject duplicate active-agent names while preserving declared order."""
        if len(active_agents) != len(set(active_agents)):
            raise ValueError("active_agents must not contain duplicate names.")
        return active_agents
