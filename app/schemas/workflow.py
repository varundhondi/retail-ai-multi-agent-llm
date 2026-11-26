"""
Pydantic v2 Schemas for Workflow & Decision Intelligence APIs.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class DatasetUploadResponse(BaseModel):
    """Response model for uploaded dataset files."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    success: bool = True
    message: str = "File uploaded successfully"
    dataset_id: str = Field(..., description="Unique dataset identifier")
    original_filename: str = Field(..., description="Original filename uploaded by user")
    stored_path: str = Field(..., description="Local server storage path for the file")
    size_bytes: int = Field(..., ge=0, description="Size of uploaded file in bytes")
    uploaded_at: str = Field(..., description="ISO 8601 upload timestamp")


class AnalyzeRequest(BaseModel):
    """Request model for dataset analysis and profiling."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    dataset_id: str | None = None
    file_path: str | None = None
    dataset_name: str = "retail_dataset"


class AnalyzeResponse(BaseModel):
    """Response model containing dataset profile and deterministic analytics report."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    success: bool = True
    dataset_name: str
    dimensions: dict[str, int]
    domain: str
    complexity_score: int
    readiness_score: int
    candidate_kpis: list[str]
    candidate_targets: list[str]
    recommended_analyses: list[str]
    data_quality_score: float | None = None
    analyzer_summaries: dict[str, Any] = Field(default_factory=dict)


class WorkflowExecuteRequest(BaseModel):
    """Request model for starting end-to-end multi-agent decision workflow."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    dataset_id: str | None = None
    file_path: str | None = None
    dataset_name: str = "retail_dataset"
    description: str = "Retail decision intelligence pipeline execution"


class WorkflowStatusResponse(BaseModel):
    """Response model detailing active agents, execution history, and workflow status."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    workflow_id: str
    status: str
    dataset_name: str
    domain: str
    active_agents: list[str]
    execution_history: list[dict[str, Any]]
    error_count: int
    created_at: str


class ExecutiveReportResponse(BaseModel):
    """Final decision intelligence report response model."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    workflow_id: str
    dataset_name: str
    domain: str
    overall_confidence: float
    participating_agents: list[str]
    fusion_summary: str
    business_knowledge: list[str]
    resolved_conflicts: list[dict[str, Any]]
    verified_evidence: list[dict[str, Any]]
    ceo_recommendations: list[dict[str, Any]]
    generated_at: str
    llm_transparency: dict[str, Any] = Field(default_factory=dict)
    stage_timings: dict[str, float] = Field(default_factory=dict)
    why_explainability: list[dict[str, Any]] = Field(default_factory=list)
