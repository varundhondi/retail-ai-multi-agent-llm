"""Correlation analysis utilities for numerical dataset features."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd


logger = logging.getLogger(__name__)


class CorrelationAnalyzer:
    """Analyze relationships and multicollinearity among numerical features.

    Missing values use pairwise-complete calculations. Constant columns are
    recorded in metadata; their undefined matrix correlations are ``None``.

    Args:
        strong_correlation_threshold: Inclusive absolute threshold used to
            classify strong relationships and multicollinearity risks.
    """

    _METHODS: tuple[str, ...] = ("pearson", "spearman", "kendall")

    def __init__(self, strong_correlation_threshold: float = 0.7) -> None:
        """Initialize the analyzer.

        Raises:
            ValueError: If the threshold is outside ``(0, 1]``.
        """
        if not 0.0 < strong_correlation_threshold <= 1.0:
            raise ValueError("strong_correlation_threshold must be in the range (0, 1].")
        self._strong_correlation_threshold = float(strong_correlation_threshold)

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Compute correlation matrices, relationships, and risk indicators.

        Args:
            dataframe: Dataset containing numerical and non-numerical columns.

        Returns:
            A structured report containing three correlation matrices,
            relationship records, feature influence rankings, and Pearson-based
            multicollinearity warnings.

        Raises:
            TypeError: If ``dataframe`` is not a pandas DataFrame.
            RuntimeError: If correlation analysis cannot be completed.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting correlation analysis",
            extra={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        )
        try:
            numerical_data = self._select_numerical_columns(dataframe)
            numerical_columns = [str(column) for column in numerical_data.columns]
            constant_columns = self._find_constant_columns(numerical_data)
            matrices = self._compute_correlation_matrices(numerical_data)
            relationships = {
                method: self._detect_relationships(matrix, method)
                for method, matrix in matrices.items()
            }
            influential_features = self._rank_influential_features(matrices["pearson"])
            multicollinearity_warnings = self._build_multicollinearity_warnings(
                relationships["pearson"]["highly_correlated_feature_pairs"]
            )
            report = {
                "summary": self._build_summary(
                    dataframe,
                    numerical_columns,
                    constant_columns,
                    relationships,
                    influential_features,
                ),
                "correlation_matrices": {
                    method: self._matrix_to_dict(matrix) for method, matrix in matrices.items()
                },
                "relationships": relationships,
                "most_influential_features": influential_features,
                "multicollinearity_warnings": multicollinearity_warnings,
            }
            logger.info(
                "Completed correlation analysis",
                extra={
                    "numerical_columns": len(numerical_columns),
                    "constant_columns": len(constant_columns),
                    "multicollinearity_warnings": len(multicollinearity_warnings),
                },
            )
            return report
        except Exception as exc:  # pragma: no cover - defensive boundary
            logger.exception("Correlation analysis failed", exc_info=exc)
            raise RuntimeError("Failed to analyze correlations") from exc

    def _select_numerical_columns(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Return numeric, non-boolean columns from a DataFrame."""
        columns = [
            column
            for column in dataframe.columns
            if pd.api.types.is_numeric_dtype(dataframe[column])
            and not pd.api.types.is_bool_dtype(dataframe[column])
        ]
        return dataframe.loc[:, columns]

    def _find_constant_columns(self, numerical_data: pd.DataFrame) -> list[str]:
        """Return numeric columns with zero or fewer than two distinct values."""
        return [
            str(column)
            for column in numerical_data.columns
            if numerical_data[column].dropna().nunique() <= 1
        ]

    def _compute_correlation_matrices(self, numerical_data: pd.DataFrame) -> dict[str, pd.DataFrame]:
        """Compute all supported correlation matrices for numeric features."""
        return {method: numerical_data.corr(method=method) for method in self._METHODS}

    def _detect_relationships(
        self, matrix: pd.DataFrame, method: str
    ) -> dict[str, list[dict[str, Any]]]:
        """Detect strong positive, negative, and absolute correlations once per pair."""
        positive_pairs: list[dict[str, Any]] = []
        negative_pairs: list[dict[str, Any]] = []
        highly_correlated_pairs: list[dict[str, Any]] = []
        for first_index, first_feature in enumerate(matrix.columns):
            for second_feature in matrix.columns[first_index + 1 :]:
                coefficient = matrix.loc[first_feature, second_feature]
                if pd.isna(coefficient):
                    continue
                pair = self._build_pair_record(first_feature, second_feature, coefficient, method)
                if coefficient >= self._strong_correlation_threshold:
                    positive_pairs.append(pair)
                if coefficient <= -self._strong_correlation_threshold:
                    negative_pairs.append(pair)
                if abs(coefficient) >= self._strong_correlation_threshold:
                    highly_correlated_pairs.append(pair)
        return {
            "strong_positive_correlations": self._sort_pairs(positive_pairs),
            "strong_negative_correlations": self._sort_pairs(negative_pairs),
            "highly_correlated_feature_pairs": self._sort_pairs(highly_correlated_pairs),
        }

    def _build_pair_record(
        self, first_feature: Any, second_feature: Any, coefficient: float, method: str
    ) -> dict[str, Any]:
        """Create a JSON-safe correlation pair record."""
        value = round(float(coefficient), 6)
        return {
            "feature_1": str(first_feature),
            "feature_2": str(second_feature),
            "correlation": value,
            "absolute_correlation": round(abs(value), 6),
            "method": method,
        }

    def _sort_pairs(self, pairs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Sort correlation pairs by descending absolute strength."""
        return sorted(pairs, key=lambda pair: pair["absolute_correlation"], reverse=True)

    def _rank_influential_features(self, pearson_matrix: pd.DataFrame) -> list[dict[str, Any]]:
        """Rank features by mean absolute Pearson correlation to other features."""
        rankings: list[dict[str, Any]] = []
        for feature in pearson_matrix.columns:
            values = pearson_matrix.loc[feature].drop(labels=feature, errors="ignore").dropna()
            if values.empty:
                continue
            rankings.append(
                {
                    "feature": str(feature),
                    "mean_absolute_pearson_correlation": round(float(values.abs().mean()), 6),
                    "related_feature_count": int(values.shape[0]),
                }
            )
        return sorted(
            rankings,
            key=lambda item: item["mean_absolute_pearson_correlation"],
            reverse=True,
        )

    def _build_multicollinearity_warnings(
        self, pearson_pairs: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Create warnings for strongly correlated Pearson feature pairs."""
        return [
            {
                "feature_1": pair["feature_1"],
                "feature_2": pair["feature_2"],
                "pearson_correlation": pair["correlation"],
                "severity": "high" if pair["absolute_correlation"] >= 0.9 else "moderate",
                "message": (
                    f"{pair['feature_1']} and {pair['feature_2']} may introduce "
                    "multicollinearity in downstream models."
                ),
            }
            for pair in pearson_pairs
        ]

    def _build_summary(
        self,
        dataframe: pd.DataFrame,
        numerical_columns: list[str],
        constant_columns: list[str],
        relationships: dict[str, dict[str, list[dict[str, Any]]]],
        influential_features: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Build concise correlation-analysis metadata."""
        return {
            "total_rows": int(dataframe.shape[0]),
            "total_columns": int(dataframe.shape[1]),
            "numerical_columns_analyzed": numerical_columns,
            "numerical_column_count": len(numerical_columns),
            "constant_columns": constant_columns,
            "constant_column_count": len(constant_columns),
            "strong_correlation_threshold": self._strong_correlation_threshold,
            "strong_positive_correlation_counts": {
                method: len(result["strong_positive_correlations"])
                for method, result in relationships.items()
            },
            "strong_negative_correlation_counts": {
                method: len(result["strong_negative_correlations"])
                for method, result in relationships.items()
            },
            "highly_correlated_pair_counts": {
                method: len(result["highly_correlated_feature_pairs"])
                for method, result in relationships.items()
            },
            "most_influential_feature": influential_features[0]["feature"] if influential_features else None,
            "analysis_status": self._get_analysis_status(numerical_columns),
        }

    def _get_analysis_status(self, numerical_columns: list[str]) -> str:
        """Describe whether sufficient numeric features exist for pair analysis."""
        if not numerical_columns:
            return "no_numerical_columns"
        if len(numerical_columns) == 1:
            return "insufficient_numerical_columns"
        return "completed"

    def _matrix_to_dict(self, matrix: pd.DataFrame) -> dict[str, dict[str, float | None]]:
        """Convert a correlation matrix to a JSON-safe nested mapping."""
        return {
            str(row): {
                str(column): self._to_optional_float(matrix.loc[row, column])
                for column in matrix.columns
            }
            for row in matrix.index
        }

    def _to_optional_float(self, value: Any) -> float | None:
        """Convert numeric values to native floats and undefined values to None."""
        if pd.isna(value) or not np.isfinite(value):
            return None
        return round(float(value), 6)
