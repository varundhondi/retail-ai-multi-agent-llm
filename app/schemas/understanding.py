"""Pydantic models for dataset understanding responses."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class DatasetUnderstandingReport(BaseModel):
    """Structured metadata describing a dataset."""

    dataset_name: str = Field(..., description="Name of the dataset")
    dimensions: dict[str, int] = Field(..., description="Dataset dimensions")
    columns: list[str] = Field(default_factory=list, description="Column names")
    dtypes: dict[str, str] = Field(default_factory=dict, description="Column datatypes")
    numerical_columns: list[str] = Field(default_factory=list, description="Numerical columns")
    categorical_columns: list[str] = Field(default_factory=list, description="Categorical columns")
    datetime_columns: list[str] = Field(default_factory=list, description="Datetime columns")
    boolean_columns: list[str] = Field(default_factory=list, description="Boolean columns")
    possible_target_variables: list[str] = Field(default_factory=list, description="Likely target columns")
    dataset_summary: dict[str, Any] = Field(default_factory=dict, description="High-level dataset summary")
    possible_business_domain: str = Field(..., description="Likely business domain")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional dataset metadata")
