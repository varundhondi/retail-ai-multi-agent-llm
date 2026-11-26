"""Production-ready missing value analysis utilities.

This module provides a reusable ``MissingValueAnalyzer`` that inspects a pandas
DataFrame and returns structured missing-data diagnostics. The implementation is
intentionally dependency-light, uses only pandas and numpy, and handles empty,
mixed, and null-containing data gracefully.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd


logger = logging.getLogger(__name__)


class MissingValueAnalyzer:
    """Analyze missing values in a pandas DataFrame.

    The analyzer is designed as a small, reusable component that can be used by
    services or notebooks without coupling to any HTTP layer or visualization
    stack.
    """

    def __init__(self) -> None:
        """Initialize the analyzer."""

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Analyze missing values and return a structured report.

        Args:
            dataframe: Input dataset to profile.

        Returns:
            A dictionary containing dataset-level missing-value statistics and
            per-column recommendations.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting missing value analysis",
            extra={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        )

        try:
            missing_counts = dataframe.isna().sum()
            missing_percentages = self._calculate_missing_percentages(dataframe, missing_counts)
            rows_with_missing = int(dataframe.isna().any(axis=1).sum())
            columns_with_no_missing = [column for column, count in missing_counts.items() if int(count) == 0]
            columns_over_25 = [column for column, percentage in missing_percentages.items() if percentage > 25.0]
            columns_over_50 = [column for column, percentage in missing_percentages.items() if percentage > 50.0]
            columns_over_75 = [column for column, percentage in missing_percentages.items() if percentage > 75.0]

            column_reports = {
                column: self._build_column_report(column, missing_counts[column], missing_percentages[column], dataframe.shape[0])
                for column in dataframe.columns
            }

            summary = {
                "total_missing_values": int(missing_counts.sum()),
                "missing_values_per_column": {column: int(count) for column, count in missing_counts.items()},
                "missing_percentage_per_column": {column: round(float(percentage), 2) for column, percentage in missing_percentages.items()},
                "rows_with_missing_values": rows_with_missing,
                "columns_with_no_missing_values": columns_with_no_missing,
                "columns_with_over_25_percent_missing": columns_over_25,
                "columns_with_over_50_percent_missing": columns_over_50,
                "columns_with_over_75_percent_missing": columns_over_75,
                "missing_data_score": self._calculate_missing_data_score(dataframe, missing_counts),
            }

            logger.info(
                "Completed missing value analysis",
                extra={
                    "total_missing_values": summary["total_missing_values"],
                    "rows_with_missing_values": rows_with_missing,
                },
            )
            return {"summary": summary, "column_reports": column_reports}
        except Exception as exc:  # pragma: no cover - defensive handling
            logger.exception("Missing value analysis failed", exc_info=exc)
            raise RuntimeError("Failed to analyze missing values") from exc

    def _calculate_missing_percentages(self, dataframe: pd.DataFrame, missing_counts: pd.Series) -> dict[str, float]:
        """Calculate missing percentages per column.

        Args:
            dataframe: Source DataFrame.
            missing_counts: Missing count per column.

        Returns:
            A dictionary of column-to-percentage values.
        """
        total_rows = int(dataframe.shape[0])
        if total_rows == 0:
            return {column: 0.0 for column in dataframe.columns}

        return {
            column: round((float(count) / total_rows) * 100.0, 2)
            for column, count in missing_counts.items()
        }

    def _build_column_report(self, column_name: str, missing_count: int, missing_percentage: float, row_count: int) -> dict[str, Any]:
        """Create a recommendation for a single column.

        Args:
            column_name: Column name.
            missing_count: Count of missing values in the column.
            missing_percentage: Percentage of missing values in the column.
            row_count: Number of rows in the dataset.

        Returns:
            A dictionary describing the column-level missing-value assessment.
        """
        recommendation = self._recommend_action(missing_percentage)
        return {
            "column_name": column_name,
            "missing_value_count": int(missing_count),
            "missing_value_percentage": round(float(missing_percentage), 2),
            "recommendation": recommendation,
            "row_count": int(row_count),
        }

    def _recommend_action(self, missing_percentage: float) -> str:
        """Recommend one of keep, impute, or drop for a column.

        Args:
            missing_percentage: Percentage of missing values in the column.

        Returns:
            A string recommendation.
        """
        if missing_percentage > 75.0:
            return "Drop"
        if missing_percentage > 25.0:
            return "Impute"
        return "Keep"

    def _calculate_missing_data_score(self, dataframe: pd.DataFrame, missing_counts: pd.Series) -> float:
        """Compute an overall missing-data quality score.

        The score is higher when the dataset contains fewer missing values and is
        designed to be easy to interpret for downstream quality checks.

        Args:
            dataframe: Source DataFrame.
            missing_counts: Missing count per column.

        Returns:
            A float between 0.0 and 1.0, where 1.0 means no missing values.
        """
        total_cells = int(dataframe.shape[0] * dataframe.shape[1])
        if total_cells == 0:
            return 1.0

        total_missing = int(missing_counts.sum())
        score = 1.0 - (total_missing / total_cells)
        return round(float(np.clip(score, 0.0, 1.0)), 4)
