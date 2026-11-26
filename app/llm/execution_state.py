"""
Execution state tracking models for the LLM Intelligence Pipeline.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class PipelineStageStatus(str, Enum):
    """Status enumeration for an individual pipeline execution stage."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"
    VALIDATED = "VALIDATED"


class StageExecutionRecord(BaseModel):
    """Record tracking execution progress and metrics for a single pipeline stage."""

    stage_name: str = Field(..., description="Name of the pipeline stage.")
    status: PipelineStageStatus = Field(default=PipelineStageStatus.PENDING, description="Active stage status.")
    attempts: int = Field(default=0, ge=0, description="Count of execution attempts.")
    max_retries: int = Field(default=2, ge=0, description="Maximum allowed retries.")
    start_time: str | None = Field(default=None, description="ISO timestamp of stage start.")
    end_time: str | None = Field(default=None, description="ISO timestamp of stage completion.")
    latency_ms: float = Field(default=0.0, ge=0.0, description="Stage latency in milliseconds.")
    error_message: str | None = Field(default=None, description="Error message if stage failed.")
    validation_passed: bool = Field(default=False, description="Whether stage output passed validation.")
    output_data: Any | None = Field(default=None, description="Validated output data payload.")


class PipelineExecutionState(BaseModel):
    """Complete state container for an LLM reasoning pipeline run."""

    pipeline_id: str = Field(..., description="Unique execution pipeline UUID.")
    dataset_id: str | None = Field(default=None, description="Associated dataset ID.")
    workflow_id: str | None = Field(default=None, description="Associated workflow ID.")
    provider_name: str = Field(default="ollama", description="Active LLM provider used.")
    model_name: str = Field(default="llama3.2:3b-instruct-q4_K_M", description="Active model tag used.")
    overall_status: PipelineStageStatus = Field(default=PipelineStageStatus.PENDING, description="Overall pipeline status.")
    current_stage: str | None = Field(default=None, description="Name of stage currently executing.")
    stages: dict[str, StageExecutionRecord] = Field(default_factory=dict, description="Stage execution map.")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat(), description="Creation timestamp.")
    completed_at: str | None = Field(default=None, description="Completion timestamp.")
