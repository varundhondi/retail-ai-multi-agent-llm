"""Pydantic models for dataset understanding profiles."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DatasetProfile(BaseModel):
    """Structured profile describing a dataset and recommended analysis paths."""

    model_config = ConfigDict(str_strip_whitespace=True)

    dataset_name: str = Field(..., min_length=1, description="Logical dataset name")
    dataset_dimensions: dict[str, int] = Field(default_factory=dict, description="Dataset row and column counts")
    domain: Literal["Retail", "Finance", "Healthcare", "Manufacturing", "Marketing", "HR", "Generic"] = Field(...)
    column_categorization: dict[str, list[str]] = Field(default_factory=dict, description="Mapping of column types to column names")
    candidate_target_columns: list[str] = Field(default_factory=list)
    candidate_kpi_columns: list[str] = Field(default_factory=list)
    primary_business_entities: list[str] = Field(default_factory=list)
    recommended_analyses: list[str] = Field(default_factory=list)
    complexity_score: int = Field(..., ge=0, le=100)
    analysis_readiness_score: int = Field(..., ge=0, le=100)
    notes: list[str] = Field(default_factory=list)
