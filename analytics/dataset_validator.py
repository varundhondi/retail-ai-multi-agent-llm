"""Production-grade dataset validation service built on pandas and numpy.

This module is intentionally independent from FastAPI so it can be reused by
batch pipelines, ETL flows, and API handlers. It validates structural issues,
schema characteristics, data quality metrics, and integrity concerns, then
returns a structured Pydantic report.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from domain.models.dataset_validation_models import (
    DataQualitySummary,
    DatasetValidationReport,
    SchemaSummary,
    ValidationIssue,
)

logger = logging.getLogger(__name__)


class DatasetValidator:
    """Validate uploaded datasets using pandas and numpy.

    The validator follows a single-responsibility design: it inspects a
    DataFrame, produces a structured report, and raises no FastAPI-specific
    dependencies.
    """

    def __init__(self) -> None:
        """Initialize the validator with a logger."""
        self.logger = logger

    def validate_dataframe(self, dataframe: pd.DataFrame, dataset_name: str = "dataset") -> DatasetValidationReport:
        """Validate a pandas DataFrame and return a structured report.

        Args:
            dataframe: The dataset to validate.
            dataset_name: Logical name for the dataset.

        Returns:
            A structured DatasetValidationReport.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("dataframe must be a pandas DataFrame")

        issues: list[ValidationIssue] = []
        self._validate_dataset_shape(dataframe, issues)
        self._validate_schema(dataframe, issues)
        self._validate_data_quality(dataframe, issues)
        self._validate_integrity(dataframe, issues)

        schema_summary = self._build_schema_summary(dataframe)
        data_quality_summary = self._build_data_quality_summary(dataframe)
        status = "failed" if issues else "passed"

        report = DatasetValidationReport(
            dataset_name=dataset_name,
            row_count=int(dataframe.shape[0]),
            column_count=int(dataframe.shape[1]),
            validation_status=status,
            issues=issues,
            schema_summary=schema_summary,
            data_quality_summary=data_quality_summary,
        )
        self.logger.info("Dataset validation completed", extra={"dataset_name": dataset_name, "status": status})
        return report

    def _validate_dataset_shape(self, dataframe: pd.DataFrame, issues: list[ValidationIssue]) -> None:
        """Check for empty dataset, rows, columns, missing headers, and duplicate column names."""
        if dataframe.empty:
            issues.append(ValidationIssue(code="empty_dataset", message="Dataset contains no rows.", severity="error"))
            return

        if dataframe.shape[0] == 0:
            issues.append(ValidationIssue(code="empty_rows", message="Dataset has zero rows.", severity="error"))

        if dataframe.shape[1] == 0:
            issues.append(ValidationIssue(code="empty_columns", message="Dataset has zero columns.", severity="error"))

        if dataframe.duplicated().any():
            issues.append(ValidationIssue(code="duplicate_rows", message="Dataset contains duplicate rows.", severity="warning"))

        if dataframe.columns.duplicated().any():
            issues.append(ValidationIssue(code="duplicate_columns", message="Dataset contains duplicate column names.", severity="warning"))

        if any(str(column).strip() == "" for column in dataframe.columns):
            issues.append(ValidationIssue(code="blank_columns", message="Dataset contains blank column names.", severity="warning"))

        if dataframe.columns.isna().any():
            issues.append(ValidationIssue(code="missing_headers", message="Dataset contains missing or null column headers.", severity="warning"))

    def _validate_schema(self, dataframe: pd.DataFrame, issues: list[ValidationIssue]) -> None:
        """Infer schema characteristics and flag mixed datatypes."""
        for column in dataframe.columns:
            series = dataframe[column]
            if series.dtype == "object":
                if series.dropna().apply(lambda value: isinstance(value, (bool, np.bool_))).any():
                    continue

            if pd.api.types.is_numeric_dtype(series):
                continue
            if pd.api.types.is_bool_dtype(series):
                continue
            if pd.api.types.is_datetime64_any_dtype(series):
                continue
            if pd.api.types.is_object_dtype(series):
                non_null = series.dropna()
                if non_null.empty:
                    continue
                if non_null.apply(lambda value: isinstance(value, (list, dict, tuple))).any():
                    issues.append(ValidationIssue(code="mixed_datatypes", message=f"Column '{column}' contains complex objects.", severity="warning"))
                elif non_null.astype(str).str.contains(r"\d", na=False).any() and non_null.astype(str).str.contains(r"[A-Za-z]", na=False).any():
                    issues.append(ValidationIssue(code="mixed_datatypes", message=f"Column '{column}' appears to contain mixed values.", severity="warning"))

    def _validate_data_quality(self, dataframe: pd.DataFrame, issues: list[ValidationIssue]) -> None:
        """Calculate missing values, null ratios, constant columns, and infinite values."""
        if dataframe.empty:
            return

        missing_count = int(dataframe.isna().sum().sum())
        missing_percentage = round(float(missing_count / max(dataframe.size, 1) * 100), 2)
        if missing_count > 0:
            issues.append(ValidationIssue(code="missing_values", message=f"Dataset has {missing_count} missing values ({missing_percentage:.2f}%).", severity="warning"))

        for column in dataframe.columns:
            series = dataframe[column]
            null_ratio = float(series.isna().mean() * 100)
            if null_ratio > 50:
                issues.append(ValidationIssue(code="high_null_columns", message=f"Column '{column}' has {null_ratio:.2f}% missing values.", severity="warning"))

            if series.nunique(dropna=True) <= 1:
                issues.append(ValidationIssue(code="constant_columns", message=f"Column '{column}' contains a single constant value.", severity="warning"))

            numeric_series = pd.to_numeric(series, errors="coerce")
            if np.isinf(numeric_series.to_numpy(dtype=float, na_value=np.nan)).any():
                issues.append(ValidationIssue(code="infinite_values", message=f"Column '{column}' contains infinite values.", severity="warning"))

    def _validate_integrity(self, dataframe: pd.DataFrame, issues: list[ValidationIssue]) -> None:
        """Detect corrupted records, encoding problems, and delimiter-related issues."""
        if dataframe.empty:
            return

        if dataframe.apply(lambda column: column.astype(str).str.contains(r"\x00", na=False).any()).any():
            issues.append(ValidationIssue(code="corrupted_records", message="Dataset contains null-byte characters, which may indicate corruption.", severity="error"))

        obj_columns = dataframe.select_dtypes(include=["object"]).columns
        if len(obj_columns) > 0:
            sample = dataframe[obj_columns[0]].astype(str)
            if sample.str.contains(r"\ufffd", na=False).any():
                issues.append(ValidationIssue(code="encoding_issues", message="Dataset appears to contain replacement characters indicating encoding issues.", severity="warning"))

        if dataframe.shape[1] > 1:
            inferred_delimiter = self._infer_delimiter(dataframe)
            if inferred_delimiter is None and dataframe.shape[1] == 1:
                issues.append(ValidationIssue(code="invalid_delimiter", message="Dataset appears to use an invalid or unsupported delimiter.", severity="warning"))

    def _infer_delimiter(self, dataframe: pd.DataFrame) -> str | None:
        """Infer whether the data looks like a delimited format."""
        columns = dataframe.columns.astype(str)
        if any("," in column for column in columns):
            return ","
        if any(";" in column for column in columns):
            return ";"
        return None

    def _build_schema_summary(self, dataframe: pd.DataFrame) -> SchemaSummary:
        """Build a schema-based summary for the dataset."""
        numerical_columns = [column for column in dataframe.columns if pd.api.types.is_numeric_dtype(dataframe[column])]
        categorical_columns = [column for column in dataframe.columns if pd.api.types.is_object_dtype(dataframe[column])]
        datetime_columns = [column for column in dataframe.columns if pd.api.types.is_datetime64_any_dtype(dataframe[column])]
        boolean_columns = [column for column in dataframe.columns if pd.api.types.is_bool_dtype(dataframe[column])]
        mixed_datatype_columns = [column for column in dataframe.columns if self._is_mixed_dtype(dataframe[column])]
        return SchemaSummary(
            numerical_columns=numerical_columns,
            categorical_columns=categorical_columns,
            datetime_columns=datetime_columns,
            boolean_columns=boolean_columns,
            mixed_datatype_columns=mixed_datatype_columns,
        )

    def _build_data_quality_summary(self, dataframe: pd.DataFrame) -> DataQualitySummary:
        """Build a quantitative data quality summary."""
        missing_values_count = int(dataframe.isna().sum().sum())
        missing_values_percentage = round(float(missing_values_count / max(dataframe.size, 1) * 100), 2)
        constant_columns = [column for column in dataframe.columns if dataframe[column].nunique(dropna=True) <= 1]
        high_null_columns = [column for column in dataframe.columns if dataframe[column].isna().mean() > 0.5]
        cardinality = {column: int(dataframe[column].nunique(dropna=True)) for column in dataframe.columns}
        infinite_values = []
        for column in dataframe.columns:
            numeric_series = pd.to_numeric(dataframe[column], errors="coerce")
            if np.isinf(numeric_series.to_numpy(dtype=float, na_value=np.nan)).any():
                infinite_values.append(column)
        return DataQualitySummary(
            missing_values_count=missing_values_count,
            missing_values_percentage=missing_values_percentage,
            constant_columns=constant_columns,
            high_null_columns=high_null_columns,
            cardinality=cardinality,
            infinite_values=infinite_values,
        )

    def _is_mixed_dtype(self, series: pd.Series) -> bool:
        """Return True when a column appears to contain mixed data types."""
        non_null = series.dropna()
        if non_null.empty:
            return False
        inferred_types = {type(value).__name__ for value in non_null}
        return len(inferred_types) > 1
