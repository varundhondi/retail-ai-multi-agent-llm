"""Service for exploratory data analysis using pandas and numpy only."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from app.core.exceptions import APIException
from app.schemas.eda import EDAReport


class EDAService:
    """Generate structured exploratory data analysis summaries for a dataset."""

    def __init__(self) -> None:
        self._numeric_dtypes = {"int64", "float64", "int32", "float32", "int16", "float16"}

    def analyze_dataset(self, file_path: str | Path) -> EDAReport:
        """Read a dataset file and return a structured EDA report."""
        path = Path(file_path)
        if not path.exists():
            raise APIException("Dataset file does not exist", status_code=404)

        try:
            if path.suffix.lower() == ".csv":
                dataframe = pd.read_csv(path)
            else:
                dataframe = pd.read_excel(path)
        except Exception as exc:  # pragma: no cover - defensive handling
            raise APIException("Corrupted or unreadable dataset file", status_code=400) from exc

        return self._build_report(dataframe)

    def _build_report(self, dataframe: pd.DataFrame) -> EDAReport:
        """Build an EDA report from a pandas DataFrame."""
        numeric_columns = [column for column in dataframe.columns if self._is_numeric_column(dataframe[column])]
        categorical_columns = [column for column in dataframe.columns if not self._is_numeric_column(dataframe[column])]

        descriptive_stats = self._build_descriptive_statistics(dataframe, numeric_columns)
        missing_values = self._build_missing_value_analysis(dataframe)
        correlation_matrix = self._build_correlation_matrix(dataframe, numeric_columns)
        outlier_detection = self._build_outlier_detection(dataframe, numeric_columns)
        distributions = self._build_distribution_analysis(dataframe, numeric_columns)
        unique_values = self._build_unique_values_summary(dataframe)
        cardinality = self._build_cardinality_summary(dataframe)
        data_quality = self._build_data_quality_report(dataframe)

        return EDAReport(
            dimensions={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
            descriptive_statistics=descriptive_stats,
            missing_values=missing_values,
            correlation_matrix=correlation_matrix,
            outlier_detection=outlier_detection,
            distribution_analysis=distributions,
            unique_values=unique_values,
            cardinality=cardinality,
            data_quality_report=data_quality,
        )

    def _is_numeric_column(self, series: pd.Series) -> bool:
        """Return True if a column is numeric."""
        return pd.api.types.is_numeric_dtype(series)

    def _build_descriptive_statistics(self, dataframe: pd.DataFrame, numeric_columns: list[str]) -> dict[str, Any]:
        """Create descriptive statistics for numeric columns."""
        if not numeric_columns:
            return {}

        stats = dataframe[numeric_columns].describe(include="all").to_dict()
        return {column: {key: self._to_json_safe(value) for key, value in values.items()} for column, values in stats.items()}

    def _build_missing_value_analysis(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Summarize missing values by column."""
        missing_counts = dataframe.isna().sum()
        return {
            "total_missing_values": int(missing_counts.sum()),
            "by_column": {column: int(count) for column, count in missing_counts.to_dict().items()},
            "missing_percentage_by_column": {column: round(float(count / len(dataframe)) * 100, 2) if len(dataframe) else 0.0 for column, count in missing_counts.to_dict().items()},
        }

    def _build_correlation_matrix(self, dataframe: pd.DataFrame, numeric_columns: list[str]) -> dict[str, Any]:
        """Compute a correlation matrix for numeric columns."""
        if len(numeric_columns) < 2:
            return {}

        corr = dataframe[numeric_columns].corr(numeric_only=True)
        return corr.to_dict()

    def _build_outlier_detection(self, dataframe: pd.DataFrame, numeric_columns: list[str]) -> dict[str, Any]:
        """Detect outliers using the IQR method."""
        outlier_summary: dict[str, Any] = {}
        for column in numeric_columns:
            series = dataframe[column].dropna()
            if series.empty:
                continue
            q1 = float(series.quantile(0.25))
            q3 = float(series.quantile(0.75))
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            outliers = series[(series < lower_bound) | (series > upper_bound)]
            outlier_summary[column] = {
                "count": int(outliers.shape[0]),
                "lower_bound": round(lower_bound, 4),
                "upper_bound": round(upper_bound, 4),
            }
        return outlier_summary

    def _build_distribution_analysis(self, dataframe: pd.DataFrame, numeric_columns: list[str]) -> dict[str, Any]:
        """Summarize distributions for numeric columns."""
        distributions: dict[str, Any] = {}
        for column in numeric_columns:
            series = dataframe[column].dropna()
            if series.empty:
                continue
            distributions[column] = {
                "mean": round(float(series.mean()), 4),
                "median": round(float(series.median()), 4),
                "std": round(float(series.std()), 4),
                "skewness": round(float(series.skew()), 4),
            }
        return distributions

    def _build_unique_values_summary(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Summarize unique values by column."""
        return {
            column: {
                "unique_count": int(dataframe[column].nunique(dropna=True)),
                "sample_values": [self._to_json_safe(value) for value in dataframe[column].dropna().astype(str).drop_duplicates().head(10).tolist()],
            }
            for column in dataframe.columns
        }

    def _build_cardinality_summary(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Summarize cardinality for each column."""
        return {
            column: {
                "cardinality": int(dataframe[column].nunique(dropna=True)),
                "high_cardinality": int(dataframe[column].nunique(dropna=True)) > 20,
            }
            for column in dataframe.columns
        }

    def _build_data_quality_report(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Generate a high-level data quality report."""
        missing_values = dataframe.isna().sum().sum()
        duplicate_rows = int(dataframe.duplicated().sum())
        duplicate_columns = len(set(dataframe.columns)) != len(dataframe.columns)
        return {
            "missing_values_total": int(missing_values),
            "duplicate_rows": duplicate_rows,
            "duplicate_columns": duplicate_columns,
            "complete_rows": int(dataframe.dropna().shape[0]),
            "empty_columns": [column for column in dataframe.columns if dataframe[column].isna().all()],
        }

    def _to_json_safe(self, value: Any) -> Any:
        """Convert values into JSON-safe primitives."""
        if pd.isna(value):
            return None
        if isinstance(value, (np.integer, int)):
            return int(value)
        if isinstance(value, (np.floating, float)):
            return round(float(value), 6)
        if isinstance(value, (np.bool_, bool)):
            return bool(value)
        if isinstance(value, (np.datetime64,)):
            return str(value)
        return value
