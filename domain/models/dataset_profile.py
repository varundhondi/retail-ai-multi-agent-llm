"""Production-ready Pydantic v2 models for dataset understanding.

These models provide an enterprise-style contract for describing a dataset's
business context, structural characteristics, candidate targets, KPIs, and
readiness for downstream analytics.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BusinessDomain(BaseModel):
    """Represents the inferred business domain for the dataset."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: Literal["Retail", "Finance", "Healthcare", "Manufacturing", "Marketing", "HR", "Generic"] = Field(
        ...,
        description="Primary inferred business domain.",
        examples=["Retail"],
    )
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence score for the inferred business domain.",
        examples=[0.91],
    )


class ColumnProfile(BaseModel):
    """Detailed profile for an individual column."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, description="Column name.", examples=["purchase_amount"])
    inferred_type: Literal["Numerical", "Categorical", "Datetime", "Boolean", "Identifier", "Currency", "Percentage"] = Field(
        ...,
        description="High-level semantic type inferred from the column values.",
        examples=["Currency"],
    )
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence score for the inferred type.",
        examples=[0.87],
    )
    null_percentage: float = Field(..., ge=0.0, le=100.0, description="Percentage of missing values in the column.", examples=[12.5])
    unique_count: int = Field(..., ge=0, description="Count of unique non-null values.", examples=[120])


class KPIProfile(BaseModel):
    """Represents a candidate KPI column."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, description="Name of the KPI column.", examples=["revenue"])
    category: Literal["Revenue", "Profit", "Sales", "Growth", "Conversion", "Risk", "Volume", "Other"] = Field(
        ...,
        description="Business category of the KPI.",
        examples=["Revenue"],
    )
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence for the KPI recommendation.", examples=[0.82])


class TargetRecommendation(BaseModel):
    """Represents a candidate target column for predictive modeling."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, description="Candidate target column.", examples=["is_return"])
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence for target recommendation.", examples=[0.79])


class AnalysisRecommendation(BaseModel):
    """Represents a recommended downstream analysis workflow."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: Literal[
        "EDA",
        "Forecasting",
        "Customer Segmentation",
        "Classification",
        "Regression",
        "Risk Analysis",
        "Market Basket Analysis",
    ] = Field(..., description="Recommended analysis workflow.", examples=["EDA"])
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence for the analysis recommendation.", examples=[0.88])


class DatasetComplexity(BaseModel):
    """Represents the inferred complexity of the dataset."""

    model_config = ConfigDict(str_strip_whitespace=True)

    score: int = Field(..., ge=0, le=100, description="Complexity score from 0 to 100.", examples=[42])
    level: Literal["Low", "Medium", "High"] = Field(..., description="Complexity band.", examples=["Medium"])

    @field_validator("level")
    @classmethod
    def validate_level(cls, value: str) -> str:
        """Normalize the complexity level value."""
        return value.title()


class AnalysisReadiness(BaseModel):
    """Represents how ready the dataset is for downstream analysis."""

    model_config = ConfigDict(str_strip_whitespace=True)

    score: int = Field(..., ge=0, le=100, description="Readiness score from 0 to 100.", examples=[83])
    level: Literal["Not Ready", "Needs Cleaning", "Ready", "Highly Ready"] = Field(..., description="Readiness band.", examples=["Ready"])


class DatasetProfile(BaseModel):
    """Structured profile describing a dataset and its recommended analytics path."""

    model_config = ConfigDict(str_strip_whitespace=True)

    dataset_name: str = Field(..., min_length=1, description="Logical dataset name.", examples=["retail_sales"])
    dataset_dimensions: dict[str, int] = Field(
        default_factory=dict,
        description="Row and column counts for the dataset.",
        examples=[{"rows": 1000, "columns": 8}],
    )
    domain: BusinessDomain = Field(..., description="Inferred business domain and confidence score.")
    columns: list[ColumnProfile] = Field(default_factory=list, description="Per-column profiles.")
    candidate_target_columns: list[TargetRecommendation] = Field(default_factory=list, description="Candidate target columns for supervised learning.")
    candidate_kpi_columns: list[KPIProfile] = Field(default_factory=list, description="Candidate KPI columns for business monitoring.")
    primary_business_entities: list[str] = Field(default_factory=list, description="Likely business entities present in the dataset.", examples=[["customer", "product"]])
    recommended_analyses: list[AnalysisRecommendation] = Field(default_factory=list, description="Recommended downstream analyses.")
    complexity: DatasetComplexity = Field(..., description="Estimated dataset complexity.")
    readiness: AnalysisReadiness = Field(..., description="Estimated analysis readiness.")
    notes: list[str] = Field(default_factory=list, description="Operational notes for downstream users.", examples=[["Validation report available"]])
