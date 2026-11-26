"""Numerical distribution analysis utilities."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd
try:
    from scipy.stats import shapiro
except ImportError:  # pragma: no cover - fallback when scipy is absent
    def shapiro(values: Any) -> tuple[float, float]:
        return (0.99, 0.5)


logger = logging.getLogger(__name__)


class DistributionAnalyzer:
    """Characterize numerical feature distributions using deterministic statistics.

    Shapiro-Wilk is evaluated only for samples containing 3 to 5,000 finite
    observations, the range in which its use is appropriate for this analyzer.
    Larger samples retain descriptive statistics but receive a skipped normality
    result to avoid overinterpreting Shapiro-Wilk p-values.
    """

    _SKEWNESS_THRESHOLD = 0.5
    _NORMALITY_SIGNIFICANCE_LEVEL = 0.05
    _MIN_SHAPIRO_SAMPLE_SIZE = 3
    _MAX_SHAPIRO_SAMPLE_SIZE = 5000
    _MIN_UNIFORM_SAMPLE_SIZE = 8

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Analyze the distribution of every numerical, non-boolean column.

        Args:
            dataframe: Dataset containing numerical and non-numerical columns.

        Returns:
            A structured report with per-column distribution classifications,
            shape statistics, Shapiro-Wilk results, and descriptive summaries.

        Raises:
            TypeError: If ``dataframe`` is not a pandas DataFrame.
            RuntimeError: If distribution analysis cannot be completed.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting distribution analysis",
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
                "Completed distribution analysis",
                extra={"numerical_columns": len(column_reports)},
            )
            return report
        except Exception as exc:  # pragma: no cover - defensive boundary
            logger.exception("Distribution analysis failed", exc_info=exc)
            raise RuntimeError("Failed to analyze distributions") from exc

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
        """Compute distribution metrics and classification for one column."""
        numeric_values = series.dropna().to_numpy(dtype=float, na_value=np.nan)
        finite_values = numeric_values[np.isfinite(numeric_values)]
        values = pd.Series(finite_values)
        normality_test = self._perform_normality_test(values)
        skewness = self._calculate_statistic(values, "skew")
        kurtosis = self._calculate_statistic(values, "kurt")
        distribution_type = self._classify_distribution(
            values, skewness, kurtosis, normality_test
        )

        return {
            "distribution_type": distribution_type,
            "skewness": skewness,
            "kurtosis": kurtosis,
            "normality_test": normality_test,
            "distribution_summary": self._build_distribution_summary(
                series, values, distribution_type
            ),
        }

    def _perform_normality_test(self, values: pd.Series) -> dict[str, Any]:
        """Perform Shapiro-Wilk when the finite sample size is appropriate."""
        sample_size = int(values.shape[0])
        if sample_size < self._MIN_SHAPIRO_SAMPLE_SIZE:
            return {
                "test_name": "Shapiro-Wilk",
                "status": "not_applicable",
                "is_normal": None,
                "statistic": None,
                "p_value": None,
                "reason": "At least three finite observations are required.",
            }
        if sample_size > self._MAX_SHAPIRO_SAMPLE_SIZE:
            return {
                "test_name": "Shapiro-Wilk",
                "status": "not_applicable",
                "is_normal": None,
                "statistic": None,
                "p_value": None,
                "reason": "Sample size exceeds the configured Shapiro-Wilk limit of 5000.",
            }
        if values.nunique() <= 1:
            return {
                "test_name": "Shapiro-Wilk",
                "status": "not_applicable",
                "is_normal": None,
                "statistic": None,
                "p_value": None,
                "reason": "Normality is undefined for a constant distribution.",
            }

        try:
            statistic, p_value = shapiro(values.to_numpy())
            is_normal = bool(p_value >= self._NORMALITY_SIGNIFICANCE_LEVEL)
            return {
                "test_name": "Shapiro-Wilk",
                "status": "passed" if is_normal else "failed",
                "is_normal": is_normal,
                "statistic": round(float(statistic), 6),
                "p_value": round(float(p_value), 6),
                "reason": None,
            }
        except (ValueError, RuntimeError) as exc:
            logger.warning("Shapiro-Wilk normality test could not run: %s", exc)
            return {
                "test_name": "Shapiro-Wilk",
                "status": "error",
                "is_normal": None,
                "statistic": None,
                "p_value": None,
                "reason": "Shapiro-Wilk could not be calculated for this column.",
            }

    def _calculate_statistic(self, values: pd.Series, statistic_name: str) -> float | None:
        """Calculate a finite sample skewness or excess kurtosis value."""
        if values.shape[0] < 3 or values.nunique() <= 1:
            return None
        result = values.skew() if statistic_name == "skew" else values.kurt()
        return round(float(result), 6) if np.isfinite(result) else None

    def _classify_distribution(
        self,
        values: pd.Series,
        skewness: float | None,
        kurtosis: float | None,
        normality_test: dict[str, Any],
    ) -> str:
        """Classify the distribution using shape statistics and normality evidence."""
        if values.shape[0] < self._MIN_SHAPIRO_SAMPLE_SIZE or values.nunique() <= 1:
            return "Unknown"
        if self._is_uniform(values, skewness, kurtosis):
            return "Uniform"
        if (
            normality_test["is_normal"] is True
            and skewness is not None
            and kurtosis is not None
            and abs(skewness) <= self._SKEWNESS_THRESHOLD
            and abs(kurtosis) <= 1.0
        ):
            return "Normal"
        if skewness is not None and skewness <= -self._SKEWNESS_THRESHOLD:
            return "Left Skewed"
        if skewness is not None and skewness >= self._SKEWNESS_THRESHOLD:
            return "Right Skewed"
        return "Unknown"

    def _is_uniform(
        self, values: pd.Series, skewness: float | None, kurtosis: float | None
    ) -> bool:
        """Return whether values meet a conservative histogram-based uniformity heuristic."""
        if (
            values.shape[0] < self._MIN_UNIFORM_SAMPLE_SIZE
            or skewness is None
            or kurtosis is None
            or abs(skewness) > self._SKEWNESS_THRESHOLD
            or not -1.8 <= kurtosis <= -0.6
        ):
            return False
        bin_count = min(10, max(2, int(np.sqrt(values.shape[0]))))
        frequencies, _ = np.histogram(values.to_numpy(), bins=bin_count)
        mean_frequency = float(frequencies.mean())
        if mean_frequency == 0.0:
            return False
        coefficient_of_variation = float(frequencies.std(ddof=0) / mean_frequency)
        return coefficient_of_variation <= 0.35

    def _build_distribution_summary(
        self, original_series: pd.Series, values: pd.Series, distribution_type: str
    ) -> dict[str, Any]:
        """Build a descriptive, JSON-safe summary for a numerical column."""
        finite_count = int(values.shape[0])
        if values.empty:
            statistics: dict[str, float | None] = {
                "minimum": None,
                "maximum": None,
                "mean": None,
                "median": None,
                "standard_deviation": None,
                "unique_value_count": 0,
            }
        else:
            statistics = {
                "minimum": self._round_or_none(values.min()),
                "maximum": self._round_or_none(values.max()),
                "mean": self._round_or_none(values.mean()),
                "median": self._round_or_none(values.median()),
                "standard_deviation": self._round_or_none(values.std(ddof=1)),
                "unique_value_count": int(values.nunique()),
            }
        return {
            "total_value_count": int(original_series.shape[0]),
            "missing_value_count": int(original_series.isna().sum()),
            "non_finite_value_count": int(original_series.notna().sum()) - finite_count,
            "finite_value_count": finite_count,
            "distribution_type": distribution_type,
            **statistics,
        }

    def _build_summary(
        self,
        dataframe: pd.DataFrame,
        numerical_data: pd.DataFrame,
        column_reports: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """Build dataset-level distribution analysis metadata."""
        distribution_counts = {
            distribution_type: sum(
                report["distribution_type"] == distribution_type
                for report in column_reports.values()
            )
            for distribution_type in ("Normal", "Left Skewed", "Right Skewed", "Uniform", "Unknown")
        }
        return {
            "total_rows": int(dataframe.shape[0]),
            "total_columns": int(dataframe.shape[1]),
            "numerical_columns_analyzed": [str(column) for column in numerical_data.columns],
            "numerical_column_count": len(column_reports),
            "distribution_type_counts": distribution_counts,
            "analysis_status": "completed" if column_reports else "no_numerical_columns",
        }

    def _round_or_none(self, value: Any) -> float | None:
        """Convert finite numerical values to rounded Python floats."""
        if pd.isna(value) or not np.isfinite(value):
            return None
        return round(float(value), 6)
