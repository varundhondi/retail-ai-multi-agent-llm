"""Schema definitions for visualization service responses."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class VisualizationRequest(BaseModel):
    """Request model for generating Plotly visualization figures."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    dataset_id: str | None = Field(default=None, description="Unique identifier of uploaded dataset")
    file_path: str | None = Field(default=None, description="Direct local storage path for dataset file")
    chart_type: str = Field(
        ...,
        description="Type of chart to generate: 'histogram', 'boxplot', 'scatter', 'correlation', 'bar', 'pie', 'line'",
    )
    column: str | None = Field(default=None, description="Target column for single-variable charts")
    x_column: str | None = Field(default=None, description="X-axis column name")
    y_column: str | None = Field(default=None, description="Y-axis column name")
    group_by: str | None = Field(default=None, description="Grouping column for boxplots")
    columns: list[str] | None = Field(default=None, description="List of numeric columns for correlation heatmap")
    values_column: str | None = Field(default=None, description="Values column for pie charts")
    names_column: str | None = Field(default=None, description="Names column for pie charts")


class VisualizationResponse(BaseModel):
    """Simple wrapper for a Plotly figure payload."""

    chart_type: str = Field(..., description="Type of chart requested")
    figure: dict[str, Any] = Field(..., description="Serialized Plotly figure")

