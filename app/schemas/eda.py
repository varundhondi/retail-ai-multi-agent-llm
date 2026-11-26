"""Pydantic models for exploratory data analysis responses."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class EDAReport(BaseModel):
    """Structured report for exploratory data analysis."""

    dimensions: dict[str, int] = Field(..., description="Dataset dimensions")
    descriptive_statistics: dict[str, Any] = Field(default_factory=dict, description="Descriptive statistics")
    missing_values: dict[str, Any] = Field(default_factory=dict, description="Missing value analysis")
    correlation_matrix: dict[str, Any] = Field(default_factory=dict, description="Correlation matrix")
    outlier_detection: dict[str, Any] = Field(default_factory=dict, description="Outlier detection summary")
    distribution_analysis: dict[str, Any] = Field(default_factory=dict, description="Distribution analysis")
    unique_values: dict[str, Any] = Field(default_factory=dict, description="Unique values summary")
    cardinality: dict[str, Any] = Field(default_factory=dict, description="Cardinality summary")
    data_quality_report: dict[str, Any] = Field(default_factory=dict, description="Data quality report")
