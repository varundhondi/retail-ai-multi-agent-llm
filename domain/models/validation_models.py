"""Production-ready Pydantic v2 models for dataset validation.

These models define a stable contract for validation results, data quality
summaries, column-level profiles, and operational status reporting.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ValidationIssue(BaseModel):
    """Represents an individual validation finding."""

    model_config = ConfigDict(str_strip_whitespace=True)

    code: str = Field(
        ...,
        min_length=1,
        description="Machine-readable issue identifier.",
        examples=["missing_values"],
    )
    message: str = Field(
        ...,
        min_length=1,
        description="Human-readable explanation of the issue.",
        examples=["Dataset contains 12 missing values."],
    )
    severity: Literal["info", "warning", "error"] = Field(
        default="warning",
        description="Severity level of the issue.",
        examples=["warning"],
    )


class ColumnProfile(BaseModel):
    """Column-level profile for a dataset attribute."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, description="Column name.", examples=["customer_id"])
    dtype: str = Field(..., description="Inferred pandas dtype.", examples=["int64"])
    null_count: int = Field(..., ge=0, description="Number of null values in the column.", examples=[2])
    null_percentage: float = Field(..., ge=0.0, le=100.0, description="Percentage of null values.", examples=[12.5])
    unique_count: int = Field(..., ge=0, description="Number of unique non-null values.", examples=[10])
    cardinality: int = Field(..., ge=0, description="Cardinality of the column values.", examples=[10])
    is_constant: bool = Field(default=False, description="Whether the column contains a single constant value.")
    inferred_type: str = Field(
        ...,
        description="High-level inference such as numerical, categorical, datetime, or boolean.",
        examples=["categorical"],
    )


class DatasetStatistics(BaseModel):
    """High-level statistics about the dataset."""

    model_config = ConfigDict(str_strip_whitespace=True)

    row_count: int = Field(..., ge=0, description="Total number of rows.", examples=[1000])
    column_count: int = Field(..., ge=0, description="Total number of columns.", examples=[8])
    missing_values_count: int = Field(..., ge=0, description="Total missing values across the dataset.", examples=[42])
    missing_values_percentage: float = Field(..., ge=0.0, le=100.0, description="Percentage of missing values across the dataset.", examples=[1.2])
    duplicate_rows: int = Field(..., ge=0, description="Number of duplicate rows detected.", examples=[3])
    duplicate_columns: int = Field(..., ge=0, description="Number of duplicate column names detected.", examples=[0])
    constant_columns: list[str] = Field(default_factory=list, description="Columns with a single constant value.", examples=[["region"]])
    high_null_columns: list[str] = Field(default_factory=list, description="Columns with null values above 50%.", examples=[["notes"]])
    infinite_values: list[str] = Field(default_factory=list, description="Columns containing infinite values.", examples=[["sales"]])


class ValidationSummary(BaseModel):
    """Aggregated validation summary for the dataset."""

    model_config = ConfigDict(str_strip_whitespace=True)

    status: Literal["passed", "failed"] = Field(
        ...,
        description="Overall validation outcome.",
        examples=["failed"],
    )
    quality_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Overall quality score from 0 to 100, where 100 means no issues detected.",
        examples=[87.5],
    )
    issue_count: int = Field(..., ge=0, description="Total number of issues discovered.", examples=[3])
    error_count: int = Field(..., ge=0, description="Number of errors (severity error).", examples=[1])
    warning_count: int = Field(..., ge=0, description="Number of warnings.", examples=[2])
    info_count: int = Field(..., ge=0, description="Number of informational findings.", examples=[0])

    @field_validator("quality_score")
    @classmethod
    def validate_quality_score(cls, value: float) -> float:
        """Ensure the score remains within the expected range."""
        return round(value, 2)


class DatasetValidationReport(BaseModel):
    """Structured report for a validated dataset."""

    model_config = ConfigDict(str_strip_whitespace=True)

    dataset_name: str = Field(
        ...,
        min_length=1,
        description="Logical name of the dataset being validated.",
        examples=["sales_export"],
    )
    statistics: DatasetStatistics = Field(..., description="High-level dataset statistics.")
    columns: list[ColumnProfile] = Field(default_factory=list, description="Column-level profiling information.")
    issues: list[ValidationIssue] = Field(default_factory=list, description="List of discovered validation issues.")
    summary: ValidationSummary = Field(..., description="Aggregated validation summary.")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="UTC timestamp when the report was generated.")
