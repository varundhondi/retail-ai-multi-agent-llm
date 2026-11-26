"""Outlier detection utilities for numerical dataset features."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd


logger = logging.getLogger(__name__)


class OutlierAnalyzer:
    """Detect numerical outliers using IQR, Z-score, and modified Z-score.

    The analyzer uses only deterministic statistical methods. Missing values are
    excluded from each calculation and are never classified as outliers.

    Args:
        iqr_multiplier: Multiplier applied to the interquartile range.
        z_score_threshold: Absolute Z-score required to classify an outlier.
        modified_z_score_threshold: Absolute modified Z-score required to
            classify an outlier.
    """

    _TREATMENT_KEEP_THRESHOLD = 1.0
    _TREATMENT_CAP_THRESHOLD = 5.0
    _MODIFIED_Z_SCALE_FACTOR = 0.6745

    def __init__(
        self,
        iqr_multiplier: float = 1.5,
        z_score_threshold: float = 3.0,
        modified_z_score_threshold: float = 3.5,
    ) -> None:
        """Initialize the analyzer with validated detection thresholds."""
        if iqr_multiplier <= 0.0:
            raise ValueError("iqr_multiplier must be greater than zero.")
        if z_score_threshold <= 0.0:
            raise ValueError("z_score_threshold must be greater than zero.")
        if modified_z_score_threshold <= 0.0:
            raise ValueError("modified_z_score_threshold must be greater than zero.")

        self._iqr_multiplier = float(iqr_multiplier)
        self._z_score_threshold = float(z_score_threshold)
        self._modified_z_score_threshold = float(modified_z_score_threshold)

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Detect outliers in every numerical, non-boolean column.

        Args:
            dataframe: Dataset that may contain numerical, categorical, and
                missing values.

        Returns:
            A structured report with method-specific findings for every
            numerical column and aggregate analysis metadata.

        Raises:
            TypeError: If ``dataframe`` is not a pandas DataFrame.
            RuntimeError: If outlier analysis cannot be completed.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting outlier analysis",
            extra={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        )
        try:
            numerical_data = self._select_numerical_columns(dataframe)
            column_reports = {
                str(column): self._analyze_column(numerical_data[column])
                for column in numerical_data.columns
            }
            report = {
                "summary": self._build_summary(dataframe, numerical_data, column_reports),
                "column_reports": column_reports,
            }
            logger.info(
                "Completed outlier analysis",
                extra={"numerical_columns": len(column_reports)},
            )
            return report
        except Exception as exc:  # pragma: no cover - defensive boundary
            logger.exception("Outlier analysis failed", exc_info=exc)
            raise RuntimeError("Failed to analyze outliers") from exc

    def _select_numerical_columns(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Return numerical columns while excluding boolean features."""
        columns = [
            column
            for column in dataframe.columns
            if pd.api.types.is_numeric_dtype(dataframe[column])
            and not pd.api.types.is_bool_dtype(dataframe[column])
        ]
        return dataframe.loc[:, columns]

    def _analyze_column(self, series: pd.Series) -> dict[str, Any]:
        """Run all supported outlier methods for one numerical column."""
        values = series.dropna().astype(float)
        return {
            "non_null_count": int(values.shape[0]),
            "missing_value_count": int(series.isna().sum()),
            "iqr": self._analyze_iqr(values),
            "z_score": self._analyze_z_score(values),
            "modified_z_score": self._analyze_modified_z_score(values),
        }

    def _analyze_iqr(self, values: pd.Series) -> dict[str, Any]:
        """Identify values outside Tukey IQR fences."""
        if values.empty:
            return self._empty_method_report()

        first_quartile = float(values.quantile(0.25))
        third_quartile = float(values.quantile(0.75))
        interquartile_range = third_quartile - first_quartile
        lower_bound = first_quartile - self._iqr_multiplier * interquartile_range
        upper_bound = third_quartile + self._iqr_multiplier * interquartile_range
        mask = (values < lower_bound) | (values > upper_bound)
        return self._build_method_report(values, mask, lower_bound, upper_bound)

    def _analyze_z_score(self, values: pd.Series) -> dict[str, Any]:
        """Identify values whose absolute Z-score exceeds the configured threshold."""
        if values.empty:
            return self._empty_method_report()

        mean = float(values.mean())
        standard_deviation = float(values.std(ddof=0))
        if np.isclose(standard_deviation, 0.0):
            return self._build_method_report(values, pd.Series(False, index=values.index), mean, mean)

        lower_bound = mean - self._z_score_threshold * standard_deviation
        upper_bound = mean + self._z_score_threshold * standard_deviation
        z_scores = (values - mean) / standard_deviation
        mask = z_scores.abs() > self._z_score_threshold
        return self._build_method_report(values, mask, lower_bound, upper_bound)

    def _analyze_modified_z_score(self, values: pd.Series) -> dict[str, Any]:
        """Identify outliers using median absolute deviation (MAD)."""
        if values.empty:
            return self._empty_method_report()

        median = float(values.median())
        median_absolute_deviation = float((values - median).abs().median())
        if np.isclose(median_absolute_deviation, 0.0):
            return self._build_method_report(values, pd.Series(False, index=values.index), median, median)

        lower_bound = median - (
            self._modified_z_score_threshold * median_absolute_deviation
            / self._MODIFIED_Z_SCALE_FACTOR
        )
        upper_bound = median + (
            self._modified_z_score_threshold * median_absolute_deviation
            / self._MODIFIED_Z_SCALE_FACTOR
        )
        modified_z_scores = (
            self._MODIFIED_Z_SCALE_FACTOR * (values - median) / median_absolute_deviation
        )
        mask = modified_z_scores.abs() > self._modified_z_score_threshold
        return self._build_method_report(values, mask, lower_bound, upper_bound)

    def _build_method_report(
        self,
        values: pd.Series,
        outlier_mask: pd.Series,
        lower_bound: float,
        upper_bound: float,
    ) -> dict[str, Any]:
        """Build a consistent result structure for a detection method."""
        outlier_indices = [self._to_native(index) for index in values.index[outlier_mask]]
        outlier_count = len(outlier_indices)
        outlier_percentage = (outlier_count / len(values)) * 100.0 if len(values) else 0.0
        return {
            "outlier_count": outlier_count,
            "outlier_percentage": round(float(outlier_percentage), 2),
            "row_indices": outlier_indices,
            "lower_bound": self._round_or_none(lower_bound),
            "upper_bound": self._round_or_none(upper_bound),
            "recommended_treatment": self._recommend_treatment(outlier_percentage),
        }

    def _empty_method_report(self) -> dict[str, Any]:
        """Return a method result for a column containing no usable values."""
        return {
            "outlier_count": 0,
            "outlier_percentage": 0.0,
            "row_indices": [],
            "lower_bound": None,
            "upper_bound": None,
            "recommended_treatment": "Keep",
        }

    def _recommend_treatment(self, outlier_percentage: float) -> str:
        """Recommend a treatment according to the detected outlier rate."""
        if outlier_percentage <= self._TREATMENT_KEEP_THRESHOLD:
            return "Keep"
        if outlier_percentage <= self._TREATMENT_CAP_THRESHOLD:
            return "Cap"
        return "Remove"

    def _build_summary(
        self,
        dataframe: pd.DataFrame,
        numerical_data: pd.DataFrame,
        column_reports: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """Build aggregate metadata and method-level outlier totals."""
        methods = ("iqr", "z_score", "modified_z_score")
        return {
            "total_rows": int(dataframe.shape[0]),
            "total_columns": int(dataframe.shape[1]),
            "numerical_columns_analyzed": [str(column) for column in numerical_data.columns],
            "numerical_column_count": len(column_reports),
            "method_outlier_counts": {
                method: sum(report[method]["outlier_count"] for report in column_reports.values())
                for method in methods
            },
            "method_columns_with_outliers": {
                method: sum(
                    report[method]["outlier_count"] > 0 for report in column_reports.values()
                )
                for method in methods
            },
            "analysis_status": "completed" if column_reports else "no_numerical_columns",
        }

    def _round_or_none(self, value: float) -> float | None:
        """Return a finite float rounded for serialization, otherwise ``None``."""
        if not np.isfinite(value):
            return None
        return round(float(value), 6)

    def _to_native(self, value: Any) -> Any:
        """Convert common pandas and NumPy index scalars to JSON-friendly values."""
        if isinstance(value, pd.Timestamp):
            return value.isoformat()
        if isinstance(value, (np.integer, int)):
            return int(value)
        if isinstance(value, (np.floating, float)):
            return float(value)
        if isinstance(value, (np.bool_, bool)):
            return bool(value)
        return str(value) if not isinstance(value, str) else value
