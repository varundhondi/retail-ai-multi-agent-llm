"""Pydantic models for dataset validation reports."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ValidationIssue(BaseModel):
    """Represents a single discovered validation problem."""

    model_config = ConfigDict(str_strip_whitespace=True)

    code: str = Field(..., description="Machine-readable issue identifier")
    message: str = Field(..., description="Human-readable explanation of the issue")
    severity: Literal["info", "warning", "error"] = Field(default="warning")


class DataQualitySummary(BaseModel):
    """Summary of core data quality metrics."""

    missing_values_count: int = Field(..., ge=0)
    missing_values_percentage: float = Field(..., ge=0.0)
    constant_columns: list[str] = Field(default_factory=list)
    high_null_columns: list[str] = Field(default_factory=list)
    cardinality: dict[str, int] = Field(default_factory=dict)
    infinite_values: list[str] = Field(default_factory=list)


class SchemaSummary(BaseModel):
    """High-level schema inference summary."""

    numerical_columns: list[str] = Field(default_factory=list)
    categorical_columns: list[str] = Field(default_factory=list)
    datetime_columns: list[str] = Field(default_factory=list)
    boolean_columns: list[str] = Field(default_factory=list)
    mixed_datatype_columns: list[str] = Field(default_factory=list)


class DatasetValidationReport(BaseModel):
    """Structured validation report for a dataset."""

    model_config = ConfigDict(str_strip_whitespace=True)

    dataset_name: str = Field(..., min_length=1)
    row_count: int = Field(..., ge=0)
    column_count: int = Field(..., ge=0)
    validation_status: Literal["passed", "failed"]
    issues: list[ValidationIssue] = Field(default_factory=list)
    schema_summary: SchemaSummary = Field(default_factory=SchemaSummary)
    data_quality_summary: DataQualitySummary = Field(default_factory=DataQualitySummary)
    created_at: datetime = Field(default_factory=datetime.utcnow)
