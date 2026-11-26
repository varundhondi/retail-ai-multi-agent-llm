"""Domain models for unified analytics execution reports."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class AnalyzerExecutionMetadata(BaseModel):
    """Execution status and timing information for one analytics component."""

    model_config = ConfigDict(str_strip_whitespace=True)

    status: Literal["completed", "failed"]
    execution_time_seconds: float = Field(..., ge=0.0)
    error: str | None = None


class AnalyticsReport(BaseModel):
    """Unified output produced by the analytics orchestration layer."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    input_dimensions: dict[str, int] = Field(default_factory=dict)
    analyzer_results: dict[str, dict[str, Any]] = Field(default_factory=dict)
    execution_metadata: dict[str, AnalyzerExecutionMetadata] = Field(default_factory=dict)
    errors: dict[str, str] = Field(default_factory=dict)
    summary: dict[str, Any] | None = None
