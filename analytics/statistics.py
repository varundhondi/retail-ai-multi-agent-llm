"""Production-ready dataset statistics analysis utilities.

This module provides a reusable ``StatisticsAnalyzer`` that inspects a pandas
DataFrame and returns structured summary statistics for numerical, categorical,
and dataset-level properties. The implementation is intentionally dependency-light,
uses only pandas and numpy, and handles empty, mixed, and null-containing data
gracefully.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd


logger = logging.getLogger(__name__)


class StatisticsAnalyzer:
    """Analyze a pandas DataFrame and produce structured statistics.

    The analyzer separates concerns into small, reusable methods so that each
    piece of logic can be tested independently and extended without affecting
    the rest of the implementation.
    """

    def __init__(self) -> None:
        """Initialize the analyzer."""
        self._numeric_dtypes = {"int64", "float64", "int32", "float32", "int16", "float16", "uint8", "uint16", "uint32", "uint64"}

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Analyze a DataFrame and return a structured statistics report.

        Args:
            dataframe: Input dataset to profile.

        Returns:
            A dictionary containing dataset-level statistics, numerical column
            summaries, categorical column summaries, and column-type metadata.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting statistics analysis",
            extra={
                "rows": int(dataframe.shape[0]),
                "columns": int(dataframe.shape[1]),
            },
        )

        numerical_columns = self._get_numerical_columns(dataframe)
        categorical_columns = self._get_categorical_columns(dataframe)
        datetime_columns = self._get_datetime_columns(dataframe)
        boolean_columns = self._get_boolean_columns(dataframe)

        report = {
            "dataset_statistics": self._build_dataset_statistics(dataframe, numerical_columns, categorical_columns, datetime_columns, boolean_columns),
            "numerical_columns": {
                column: self._analyze_numerical_column(dataframe[column])
                for column in numerical_columns
            },
            "categorical_columns": {
                column: self._analyze_categorical_column(dataframe[column])
                for column in categorical_columns
            },
            "column_types": {
                column: self._infer_column_kind(dataframe[column])
                for column in dataframe.columns
            },
        }

        logger.info(
            "Completed statistics analysis",
            extra={
                "numerical_columns": len(numerical_columns),
                "categorical_columns": len(categorical_columns),
                "datetime_columns": len(datetime_columns),
                "boolean_columns": len(boolean_columns),
            },
        )
        return report

    def _build_dataset_statistics(
        self,
        dataframe: pd.DataFrame,
        numerical_columns: list[str],
        categorical_columns: list[str],
        datetime_columns: list[str],
        boolean_columns: list[str],
    ) -> dict[str, Any]:
        """Build dataset-level aggregate statistics."""
        total_rows = int(dataframe.shape[0])
        total_columns = int(dataframe.shape[1])
        total_missing = int(dataframe.isna().sum().sum())

        return {
            "total_rows": total_rows,
            "total_columns": total_columns,
            "numerical_columns": len(numerical_columns),
            "categorical_columns": len(categorical_columns),
            "datetime_columns": len(datetime_columns),
            "boolean_columns": len(boolean_columns),
            "missing_value_count": total_missing,
            "missing_value_percentage": round((total_missing / (total_rows * total_columns)) * 100, 2) if total_rows and total_columns else 0.0,
        }

    def _get_numerical_columns(self, dataframe: pd.DataFrame) -> list[str]:
        """Return columns that are numeric and not boolean."""
        return [column for column in dataframe.columns if self._is_numerical_column(dataframe[column])]

    def _get_categorical_columns(self, dataframe: pd.DataFrame) -> list[str]:
        """Return columns that are categorical in nature."""
        return [
            column
            for column in dataframe.columns
            if not self._is_numerical_column(dataframe[column])
            and not self._is_datetime_column(dataframe[column])
            and not self._is_boolean_column(dataframe[column])
        ]

    def _get_datetime_columns(self, dataframe: pd.DataFrame) -> list[str]:
        """Return datetime-like columns."""
        return [column for column in dataframe.columns if self._is_datetime_column(dataframe[column])]

    def _get_boolean_columns(self, dataframe: pd.DataFrame) -> list[str]:
        """Return boolean columns."""
        return [column for column in dataframe.columns if self._is_boolean_column(dataframe[column])]

    def _infer_column_kind(self, series: pd.Series) -> str:
        """Infer the semantic type of a series."""
        if self._is_boolean_column(series):
            return "boolean"
        if self._is_datetime_column(series):
            return "datetime"
        if self._is_numerical_column(series):
            return "numerical"
        return "categorical"

    def _is_numerical_column(self, series: pd.Series) -> bool:
        """Return True when a series is numeric and not boolean."""
        return pd.api.types.is_numeric_dtype(series) and not self._is_boolean_column(series)

    def _is_datetime_column(self, series: pd.Series) -> bool:
        """Return True when a series is datetime-like."""
        return pd.api.types.is_datetime64_any_dtype(series)

    def _is_boolean_column(self, series: pd.Series) -> bool:
        """Return True when a series is boolean."""
        return pd.api.types.is_bool_dtype(series)

    def _analyze_numerical_column(self, series: pd.Series) -> dict[str, Any]:
        """Compute descriptive statistics for a numerical column."""
        clean_series = series.dropna()

        if clean_series.empty:
            return {
                "count": 0,
                "mean": None,
                "median": None,
                "mode": None,
                "min": None,
                "max": None,
                "range": None,
                "variance": None,
                "std": None,
                "skewness": None,
                "kurtosis": None,
                "q1": None,
                "q2": None,
                "q3": None,
                "iqr": None,
            }

        mode_values = clean_series.mode(dropna=True)
        q1 = float(clean_series.quantile(0.25))
        q3 = float(clean_series.quantile(0.75))
        iqr = q3 - q1

        return {
            "count": int(clean_series.shape[0]),
            "mean": self._to_native(clean_series.mean()),
            "median": self._to_native(clean_series.median()),
            "mode": self._to_native(mode_values.iloc[0]) if not mode_values.empty else None,
            "min": self._to_native(clean_series.min()),
            "max": self._to_native(clean_series.max()),
            "range": self._to_native(clean_series.max() - clean_series.min()),
            "variance": self._to_native(clean_series.var(ddof=1)),
            "std": self._to_native(clean_series.std(ddof=1)),
            "skewness": self._to_native(clean_series.skew()),
            "kurtosis": self._to_native(clean_series.kurt()),
            "q1": self._to_native(q1),
            "q2": self._to_native(clean_series.median()),
            "q3": self._to_native(q3),
            "iqr": self._to_native(iqr),
        }

    def _analyze_categorical_column(self, series: pd.Series) -> dict[str, Any]:
        """Compute categorical summary statistics for a column."""
        non_null_values = series.dropna()
        total_missing = int(series.isna().sum())
        total_rows = int(series.shape[0])
        most_frequent_value = None
        frequency_of_most_frequent = 0

        if not non_null_values.empty:
            value_counts = non_null_values.value_counts(dropna=False)
            most_frequent_value = self._to_native(value_counts.index[0])
            frequency_of_most_frequent = int(value_counts.iloc[0])

        cardinality = int(non_null_values.nunique(dropna=True))

        return {
            "unique_values": int(non_null_values.nunique(dropna=True)),
            "cardinality": cardinality,
            "most_frequent_value": most_frequent_value,
            "frequency_of_most_frequent_value": frequency_of_most_frequent,
            "missing_value_count": total_missing,
            "missing_value_percentage": round((total_missing / total_rows) * 100, 2) if total_rows else 0.0,
        }

    def _to_native(self, value: Any) -> Any:
        """Convert numpy/pandas scalar values to native Python values."""
        if pd.isna(value):
            return None
        if isinstance(value, (np.integer, int)):
            return int(value)
        if isinstance(value, (np.floating, float)):
            return float(value)
        if isinstance(value, (np.bool_, bool)):
            return bool(value)
        return value
