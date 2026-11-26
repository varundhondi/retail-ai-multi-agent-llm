"""Dataset quality analysis utilities."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd


logger = logging.getLogger(__name__)


class DataQualityAnalyzer:
    """Measure dataset completeness, consistency, uniqueness, and validity.

    The analyzer applies deterministic data-quality checks only. Its overall
    health score is weighted toward completeness and validity because missing or
    unusable data directly affects downstream analysis reliability.
    """

    _WEIGHTS = {
        "completeness": 0.35,
        "consistency": 0.20,
        "uniqueness": 0.20,
        "validity": 0.25,
    }

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Calculate data-quality scores and practical recommendations.

        Args:
            dataframe: Dataset to assess.

        Returns:
            A structured report with scores from 0 to 100, data-quality ratios,
            column-level findings, consistency issues, and recommendations.

        Raises:
            TypeError: If ``dataframe`` is not a pandas DataFrame.
            RuntimeError: If data-quality analysis cannot be completed.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting data-quality analysis",
            extra={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        )
        try:
            row_count, column_count = dataframe.shape
            total_cells = int(row_count * column_count)
            missing_count = int(dataframe.isna().sum().sum())
            missing_ratio = missing_count / total_cells if total_cells else 0.0
            duplicate_count = self._count_duplicate_rows(dataframe)
            duplicate_ratio = duplicate_count / row_count if row_count else 0.0

            column_quality, consistency_issues = self._analyze_columns(dataframe)
            completeness_score = (1.0 - missing_ratio) * 100.0 if total_cells else 100.0
            uniqueness_score = (1.0 - duplicate_ratio) * 100.0 if row_count else 100.0
            consistency_score = self._calculate_consistency_score(column_quality)
            validity_score = self._calculate_validity_score(column_quality)
            overall_health_score = self._calculate_overall_health_score(
                completeness_score,
                consistency_score,
                uniqueness_score,
                validity_score,
            )

            report = {
                "summary": {
                    "total_rows": int(row_count),
                    "total_columns": int(column_count),
                    "total_cells": total_cells,
                    "completeness_score": self._round_score(completeness_score),
                    "consistency_score": self._round_score(consistency_score),
                    "uniqueness_score": self._round_score(uniqueness_score),
                    "validity_score": self._round_score(validity_score),
                    "duplicate_ratio": round(float(duplicate_ratio), 4),
                    "missing_ratio": round(float(missing_ratio), 4),
                    "overall_dataset_health_score": self._round_score(overall_health_score),
                    "quality_classification": self._classify_quality(overall_health_score),
                    "score_weights": self._WEIGHTS.copy(),
                },
                "column_quality": column_quality,
                "consistency_issues": consistency_issues,
                "recommendations": self._build_recommendations(
                    missing_ratio,
                    duplicate_ratio,
                    consistency_score,
                    validity_score,
                    consistency_issues,
                ),
            }
            logger.info(
                "Completed data-quality analysis",
                extra={
                    "health_score": report["summary"]["overall_dataset_health_score"],
                    "quality_classification": report["summary"]["quality_classification"],
                },
            )
            return report
        except Exception as exc:  # pragma: no cover - defensive boundary
            logger.exception("Data-quality analysis failed", exc_info=exc)
            raise RuntimeError("Failed to analyze data quality") from exc

    def _count_duplicate_rows(self, dataframe: pd.DataFrame) -> int:
        """Return the number of duplicate rows after their first occurrence."""
        return int(dataframe.duplicated().sum())

    def _analyze_columns(
        self, dataframe: pd.DataFrame
    ) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
        """Assess validity and representation consistency for every column."""
        column_quality: dict[str, dict[str, Any]] = {}
        consistency_issues: list[dict[str, Any]] = []
        for column in dataframe.columns:
            report, issues = self._analyze_column(dataframe[column])
            column_quality[str(column)] = report
            consistency_issues.extend(
                {"column": str(column), **issue} for issue in issues
            )
        return column_quality, consistency_issues

    def _analyze_column(self, series: pd.Series) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        """Assess a single column's completeness, validity, and consistency."""
        non_null = series.dropna()
        total_count = int(series.shape[0])
        non_null_count = int(non_null.shape[0])
        missing_count = total_count - non_null_count
        valid_count, invalid_count = self._count_valid_values(non_null, series)
        consistency_score, issues = self._assess_consistency(non_null)
        validity_score = (valid_count / non_null_count) * 100.0 if non_null_count else 100.0

        return {
            "data_type": str(series.dtype),
            "total_count": total_count,
            "non_null_count": non_null_count,
            "missing_value_count": missing_count,
            "missing_ratio": round(missing_count / total_count, 4) if total_count else 0.0,
            "valid_value_count": valid_count,
            "invalid_value_count": invalid_count,
            "validity_score": self._round_score(validity_score),
            "consistency_score": self._round_score(consistency_score),
        }, issues

    def _count_valid_values(self, non_null: pd.Series, original_series: pd.Series) -> tuple[int, int]:
        """Count values valid for their stored column type.

        Numeric values must be finite. Text values must contain non-whitespace
        characters. Other non-null values are valid at this generic quality
        layer because domain-specific constraints belong in validation modules.
        """
        if non_null.empty:
            return 0, 0
        if pd.api.types.is_numeric_dtype(original_series):
            valid_mask = np.isfinite(non_null.to_numpy(dtype=float, na_value=np.nan))
            valid_count = int(valid_mask.sum())
            return valid_count, int(non_null.shape[0] - valid_count)
        if self._is_string_series(non_null):
            valid_mask = non_null.map(lambda value: bool(value.strip()))
            valid_count = int(valid_mask.sum())
            return valid_count, int(non_null.shape[0] - valid_count)
        return int(non_null.shape[0]), 0

    def _assess_consistency(self, non_null: pd.Series) -> tuple[float, list[dict[str, Any]]]:
        """Assess representation consistency within a non-null column.

        String columns lose points when categories differ only by case or
        surrounding whitespace. Mixed Python value types are considered fully
        inconsistent because they require normalization before reliable use.
        """
        if non_null.empty:
            return 100.0, []

        type_names = {type(value).__name__ for value in non_null}
        if len(type_names) > 1:
            return 0.0, [{
                "issue_type": "mixed_value_types",
                "message": "Non-null values use multiple Python value types.",
                "detected_types": sorted(type_names),
            }]
        if not self._is_string_series(non_null):
            return 100.0, []

        raw_categories = {value for value in non_null}
        normalized_categories = {value.strip().casefold() for value in non_null}
        if len(raw_categories) == len(normalized_categories):
            return 100.0, []

        score = (len(normalized_categories) / len(raw_categories)) * 100.0
        return score, [{
            "issue_type": "inconsistent_text_representation",
            "message": "Categories differ only by letter case or surrounding whitespace.",
            "raw_category_count": len(raw_categories),
            "normalized_category_count": len(normalized_categories),
        }]

    def _is_string_series(self, series: pd.Series) -> bool:
        """Return whether every non-null value in a series is a string."""
        return not series.empty and bool(series.map(lambda value: isinstance(value, str)).all())

    def _calculate_consistency_score(self, column_quality: dict[str, dict[str, Any]]) -> float:
        """Return the mean column consistency score, or 100 for no columns."""
        if not column_quality:
            return 100.0
        return float(np.mean([report["consistency_score"] for report in column_quality.values()]))

    def _calculate_validity_score(self, column_quality: dict[str, dict[str, Any]]) -> float:
        """Return the non-null-cell-weighted validity score, or 100 if empty."""
        total_non_null = sum(report["non_null_count"] for report in column_quality.values())
        if total_non_null == 0:
            return 100.0
        total_valid = sum(report["valid_value_count"] for report in column_quality.values())
        return (total_valid / total_non_null) * 100.0

    def _calculate_overall_health_score(
        self,
        completeness_score: float,
        consistency_score: float,
        uniqueness_score: float,
        validity_score: float,
    ) -> float:
        """Calculate the weighted overall dataset health score."""
        return (
            completeness_score * self._WEIGHTS["completeness"]
            + consistency_score * self._WEIGHTS["consistency"]
            + uniqueness_score * self._WEIGHTS["uniqueness"]
            + validity_score * self._WEIGHTS["validity"]
        )

    def _classify_quality(self, score: float) -> str:
        """Map an overall health score to a quality classification."""
        if score >= 85.0:
            return "Excellent"
        if score >= 70.0:
            return "Good"
        if score >= 50.0:
            return "Fair"
        return "Poor"

    def _build_recommendations(
        self,
        missing_ratio: float,
        duplicate_ratio: float,
        consistency_score: float,
        validity_score: float,
        consistency_issues: list[dict[str, Any]],
    ) -> list[str]:
        """Generate practical recommendations from observed quality findings."""
        recommendations: list[str] = []
        if missing_ratio > 0.0:
            recommendations.append(
                "Address missing values by applying a documented imputation strategy or removing unsuitable records and columns."
            )
        if duplicate_ratio > 0.0:
            recommendations.append(
                "Review and remove duplicate rows after confirming the business key and legitimate repeat transactions."
            )
        if consistency_issues or consistency_score < 100.0:
            recommendations.append(
                "Standardize value types and normalize categorical text case and whitespace before downstream analysis."
            )
        if validity_score < 100.0:
            recommendations.append(
                "Investigate invalid values, including blank text and non-finite numerical values, then correct or exclude them."
            )
        if not recommendations:
            recommendations.append("Dataset quality is strong; continue validating new data at ingestion.")
        return recommendations

    def _round_score(self, value: float) -> float:
        """Round a score to two decimal places for stable presentation."""
        return round(float(np.clip(value, 0.0, 100.0)), 2)
