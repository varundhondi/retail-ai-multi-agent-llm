"""Reusable visualization engine for creating Plotly figures from EDA-style data."""

from __future__ import annotations

from typing import Any

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


class VisualizationService:
    """Create reusable Plotly figures for common chart types."""

    def create_histogram(self, dataframe: pd.DataFrame, column: str) -> go.Figure:
        """Create a histogram for a numeric column."""
        figure = px.histogram(dataframe, x=column, nbins=20, title=f"Histogram: {column}")
        figure.update_layout(template="plotly_white")
        return figure

    def create_boxplot(self, dataframe: pd.DataFrame, column: str, group_by: str | None = None) -> go.Figure:
        """Create a boxplot for a numeric column."""
        if group_by:
            figure = px.box(dataframe, x=group_by, y=column, title=f"Boxplot: {column} by {group_by}")
        else:
            figure = px.box(dataframe, y=column, title=f"Boxplot: {column}")
        figure.update_layout(template="plotly_white")
        return figure

    def create_scatter_plot(self, dataframe: pd.DataFrame, x_column: str, y_column: str) -> go.Figure:
        """Create a scatter plot for two numeric columns."""
        figure = px.scatter(dataframe, x=x_column, y=y_column, title=f"Scatter Plot: {x_column} vs {y_column}")
        figure.update_layout(template="plotly_white")
        return figure

    def create_correlation_heatmap(self, dataframe: pd.DataFrame, numeric_columns: list[str]) -> go.Figure:
        """Create a correlation heatmap for numeric columns."""
        correlation_matrix = dataframe[numeric_columns].corr(numeric_only=True)
        figure = px.imshow(
            correlation_matrix,
            x=correlation_matrix.columns,
            y=correlation_matrix.columns,
            color_continuous_scale="Viridis",
            title="Correlation Heatmap",
        )
        figure.update_layout(template="plotly_white")
        return figure

    def create_bar_chart(self, dataframe: pd.DataFrame, x_column: str, y_column: str) -> go.Figure:
        """Create a bar chart from grouped data."""
        figure = px.bar(dataframe, x=x_column, y=y_column, title=f"Bar Chart: {y_column} by {x_column}")
        figure.update_layout(template="plotly_white")
        return figure

    def create_pie_chart(self, dataframe: pd.DataFrame, values_column: str, names_column: str) -> go.Figure:
        """Create a pie chart."""
        figure = px.pie(dataframe, values=values_column, names=names_column, title=f"Pie Chart: {names_column}")
        figure.update_layout(template="plotly_white")
        return figure

    def create_line_chart(self, dataframe: pd.DataFrame, x_column: str, y_column: str) -> go.Figure:
        """Create a line chart."""
        figure = px.line(dataframe, x=x_column, y=y_column, title=f"Line Chart: {y_column} over {x_column}")
        figure.update_layout(template="plotly_white")
        return figure

    def figure_to_dict(self, figure: go.Figure) -> dict[str, Any]:
        """Convert a Plotly figure to a JSON-serializable dictionary."""
        import json
        return json.loads(figure.to_json())

    def render_chart(
        self,
        dataframe: pd.DataFrame,
        chart_type: str,
        column: str | None = None,
        x_column: str | None = None,
        y_column: str | None = None,
        group_by: str | None = None,
        columns: list[str] | None = None,
        values_column: str | None = None,
        names_column: str | None = None,
    ) -> dict[str, Any]:
        """Render a chart for a DataFrame based on chart_type and return a JSON dict."""
        chart_type_lower = chart_type.lower().strip()

        if chart_type_lower in {"histogram", "hist"}:
            if not column or column not in dataframe.columns:
                raise ValueError(f"Valid 'column' required for histogram. Available: {list(dataframe.columns)}")
            fig = self.create_histogram(dataframe, column=column)

        elif chart_type_lower == "boxplot":
            if not column or column not in dataframe.columns:
                raise ValueError(f"Valid 'column' required for boxplot. Available: {list(dataframe.columns)}")
            fig = self.create_boxplot(dataframe, column=column, group_by=group_by)

        elif chart_type_lower == "scatter":
            if not x_column or x_column not in dataframe.columns or not y_column or y_column not in dataframe.columns:
                raise ValueError(f"Valid 'x_column' and 'y_column' required for scatter plot.")
            fig = self.create_scatter_plot(dataframe, x_column=x_column, y_column=y_column)

        elif chart_type_lower in {"correlation", "heatmap"}:
            target_cols = columns or list(dataframe.select_dtypes(include=["number"]).columns)
            if not target_cols:
                raise ValueError("No numeric columns found for correlation heatmap.")
            fig = self.create_correlation_heatmap(dataframe, numeric_columns=target_cols)

        elif chart_type_lower == "bar":
            if not x_column or x_column not in dataframe.columns or not y_column or y_column not in dataframe.columns:
                raise ValueError("Valid 'x_column' and 'y_column' required for bar chart.")
            fig = self.create_bar_chart(dataframe, x_column=x_column, y_column=y_column)

        elif chart_type_lower == "pie":
            if not values_column or values_column not in dataframe.columns or not names_column or names_column not in dataframe.columns:
                raise ValueError("Valid 'values_column' and 'names_column' required for pie chart.")
            fig = self.create_pie_chart(dataframe, values_column=values_column, names_column=names_column)

        elif chart_type_lower == "line":
            if not x_column or x_column not in dataframe.columns or not y_column or y_column not in dataframe.columns:
                raise ValueError("Valid 'x_column' and 'y_column' required for line chart.")
            fig = self.create_line_chart(dataframe, x_column=x_column, y_column=y_column)

        else:
            raise ValueError(f"Unsupported chart_type '{chart_type}'. Choose from: histogram, boxplot, scatter, correlation, bar, pie, line.")

        return self.figure_to_dict(fig)

