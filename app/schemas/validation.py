"""Pydantic models for dataset validation responses."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ValidationReport(BaseModel):
    """Structured report describing dataset validation results."""

    is_valid: bool = Field(..., description="Whether the dataset passed validation")
    row_count: int = Field(..., description="Number of rows in the dataset")
    column_count: int = Field(..., description="Number of columns in the dataset")
    columns: list[str] = Field(default_factory=list, description="Dataset column names")
    duplicate_columns: list[str] = Field(default_factory=list, description="Duplicate column names")
    missing_headers: list[str] = Field(default_factory=list, description="Blank or missing headers")
    unsupported_dtypes: list[str] = Field(default_factory=list, description="Columns with unsupported datatypes")
    missing_values_summary: dict[str, int] = Field(default_factory=dict, description="Missing values by column")
    duplicate_rows_summary: dict[str, Any] = Field(default_factory=dict, description="Duplicate rows summary")
    errors: list[str] = Field(default_factory=list, description="Validation errors")
