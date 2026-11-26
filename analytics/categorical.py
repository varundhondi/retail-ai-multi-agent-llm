"""Categorical feature analysis utilities."""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd


logger = logging.getLogger(__name__)


class CategoricalAnalyzer:
    """Profile categorical columns and their category distributions.

    Object, string, categorical, and boolean columns are analyzed. Numerical and
    datetime columns are intentionally excluded because their distribution and
    semantics belong to dedicated numerical and temporal analyzers.
    """

    _RARE_CATEGORY_THRESHOLD_PERCENTAGE = 1.0
    _TOP_CATEGORY_LIMIT = 10

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Analyze every categorical column in a DataFrame.

        Args:
            dataframe: Dataset containing categorical and other feature types.

        Returns:
            A structured report containing frequency tables, top categories,
            rare categories, missing-value details, and distribution summaries.

        Raises:
            TypeError: If ``dataframe`` is not a pandas DataFrame.
            RuntimeError: If categorical analysis cannot be completed.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting categorical analysis",
            extra={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        )
        try:
            categorical_data = self._select_categorical_columns(dataframe)
            column_reports = {
                str(column): self._analyze_column(categorical_data[column])
                for column in categorical_data.columns
            }
            report = {
                "summary": self._build_summary(dataframe, categorical_data, column_reports),
                "column_reports": column_reports,
            }
            logger.info(
                "Completed categorical analysis",
                extra={"categorical_columns": len(column_reports)},
            )
            return report
        except Exception as exc:  # pragma: no cover - defensive boundary
            logger.exception("Categorical analysis failed", exc_info=exc)
            raise RuntimeError("Failed to analyze categorical columns") from exc

    def _select_categorical_columns(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Return columns represented by categorical, string, object, or boolean dtypes."""
        columns = [
            column
            for column in dataframe.columns
            if self._is_categorical_column(dataframe[column])
        ]
        return dataframe.loc[:, columns]

    def _is_categorical_column(self, series: pd.Series) -> bool:
        """Return whether a series should be treated as a categorical feature."""
        return bool(
            pd.api.types.is_categorical_dtype(series)
            or pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
            or pd.api.types.is_bool_dtype(series)
        )

    def _analyze_column(self, series: pd.Series) -> dict[str, Any]:
        """Create a complete categorical profile for one column."""
        total_count = int(series.shape[0])
        non_null = series.dropna()
        non_null_count = int(non_null.shape[0])
        missing_count = total_count - non_null_count
        frequency_table = self._build_frequency_table(non_null, non_null_count)
        rare_categories = [
            item
            for item in frequency_table
            if item["percentage"] < self._RARE_CATEGORY_THRESHOLD_PERCENTAGE
        ]
        dominant_category = frequency_table[0] if frequency_table else None

        return {
            "data_type": str(series.dtype),
            "unique_value_count": int(non_null.nunique(dropna=True)),
            "cardinality": int(non_null.nunique(dropna=True)),
            "frequency_table": frequency_table,
            "top_categories": frequency_table[: self._TOP_CATEGORY_LIMIT],
            "rare_categories": rare_categories,
            "missing_values": {
                "count": missing_count,
                "percentage": self._percentage(missing_count, total_count),
            },
            "dominant_category": dominant_category["category"] if dominant_category else None,
            "dominant_category_percentage": dominant_category["percentage"] if dominant_category else 0.0,
            "category_distribution_summary": {
                "total_value_count": total_count,
                "non_null_value_count": non_null_count,
                "unique_category_count": int(non_null.nunique(dropna=True)),
                "rare_category_count": len(rare_categories),
                "dominant_category_count": dominant_category["count"] if dominant_category else 0,
                "dominant_category_percentage": dominant_category["percentage"] if dominant_category else 0.0,
                "is_high_cardinality": self._is_high_cardinality(non_null_count, len(frequency_table)),
            },
        }

    def _build_frequency_table(
        self, values: pd.Series, non_null_count: int
    ) -> list[dict[str, Any]]:
        """Build a descending frequency table for non-null category values."""
        value_counts = values.value_counts(dropna=True)
        return [
            {
                "category": self._to_native(category),
                "count": int(count),
                "percentage": self._percentage(int(count), non_null_count),
            }
            for category, count in value_counts.items()
        ]

    def _is_high_cardinality(self, non_null_count: int, unique_category_count: int) -> bool:
        """Return whether category cardinality exceeds half of non-null values."""
        return bool(non_null_count and unique_category_count / non_null_count > 0.5)

    def _build_summary(
        self,
        dataframe: pd.DataFrame,
        categorical_data: pd.DataFrame,
        column_reports: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """Build dataset-level categorical-analysis metadata."""
        high_cardinality_columns = [
            column
            for column, report in column_reports.items()
            if report["category_distribution_summary"]["is_high_cardinality"]
        ]
        return {
            "total_rows": int(dataframe.shape[0]),
            "total_columns": int(dataframe.shape[1]),
            "categorical_columns_analyzed": [str(column) for column in categorical_data.columns],
            "categorical_column_count": len(column_reports),
            "high_cardinality_columns": high_cardinality_columns,
            "analysis_status": "completed" if column_reports else "no_categorical_columns",
        }

    def _percentage(self, numerator: int, denominator: int) -> float:
        """Calculate a percentage rounded for stable presentation."""
        if denominator == 0:
            return 0.0
        return round((numerator / denominator) * 100.0, 2)

    def _to_native(self, value: Any) -> Any:
        """Convert common pandas values into API-friendly category values."""
        if isinstance(value, pd.Timestamp):
            return value.isoformat()
        if isinstance(value, pd.Timedelta):
            return value.isoformat()
        if hasattr(value, "item"):
            try:
                return value.item()
            except ValueError:
                pass
        return value if isinstance(value, (str, int, float, bool)) else str(value)
