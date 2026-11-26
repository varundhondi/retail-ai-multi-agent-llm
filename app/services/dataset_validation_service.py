"""Service layer for validating uploaded datasets before downstream processing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from app.core.exceptions import APIException
from app.core.utils import CommonConstants
from app.schemas.validation import ValidationReport


class DatasetValidationService:
    """Validate uploaded datasets for structural and content quality."""

    def __init__(self) -> None:
        self.supported_extensions = {".csv", ".xlsx"}

    def validate_dataset(self, file_path: str | Path) -> ValidationReport:
        """Validate a dataset file and return a structured report."""
        path = Path(file_path)
        if not path.exists():
            raise APIException("Dataset file does not exist", status_code=404)

        if path.suffix.lower() not in self.supported_extensions:
            raise APIException(
                "Unsupported file type. Only CSV and Excel files are supported",
                status_code=400,
            )

        try:
            if path.suffix.lower() == ".csv":
                dataframe = pd.read_csv(path)
            else:
                dataframe = pd.read_excel(path)
        except Exception as exc:  # pragma: no cover - defensive handling
            raise APIException("Corrupted or unreadable dataset file", status_code=400) from exc

        report = self._build_validation_report(dataframe)
        return ValidationReport(**report)

    def _build_validation_report(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Build a structured validation result from a pandas DataFrame."""
        columns = list(dataframe.columns)
        duplicate_columns = self._find_duplicate_columns(columns)
        missing_headers = self._find_missing_headers(dataframe)
        missing_values_summary = self._summarize_missing_values(dataframe)
        duplicate_rows_summary = self._summarize_duplicate_rows(dataframe)
        unsupported_dtypes = self._find_unsupported_dtypes(dataframe)

        return {
            "is_valid": self._is_valid_dataset(
                dataframe=dataframe,
                duplicate_columns=duplicate_columns,
                missing_headers=missing_headers,
                unsupported_dtypes=unsupported_dtypes,
            ),
            "row_count": int(dataframe.shape[0]),
            "column_count": int(dataframe.shape[1]),
            "columns": columns,
            "duplicate_columns": duplicate_columns,
            "missing_headers": missing_headers,
            "unsupported_dtypes": unsupported_dtypes,
            "missing_values_summary": missing_values_summary,
            "duplicate_rows_summary": duplicate_rows_summary,
            "errors": self._collect_errors(
                dataframe=dataframe,
                duplicate_columns=duplicate_columns,
                missing_headers=missing_headers,
                unsupported_dtypes=unsupported_dtypes,
            ),
        }

    def _find_duplicate_columns(self, columns: list[str]) -> list[str]:
        """Return duplicate column names."""
        seen: set[str] = set()
        duplicates: list[str] = []
        for column in columns:
            if column in seen:
                duplicates.append(column)
            else:
                seen.add(column)
        return duplicates

    def _find_missing_headers(self, dataframe: pd.DataFrame) -> list[str]:
        """Return columns that are empty or blank."""
        return [column for column in dataframe.columns if str(column).strip() == ""]

    def _find_unsupported_dtypes(self, dataframe: pd.DataFrame) -> list[str]:
        """Return columns whose dtype is unsupported for downstream processing."""
        unsupported: list[str] = []
        for column in dataframe.columns:
            dtype = dataframe[column].dtype
            if pd.api.types.is_object_dtype(dtype):
                continue
            if pd.api.types.is_numeric_dtype(dtype) or pd.api.types.is_bool_dtype(dtype):
                continue
            if pd.api.types.is_datetime64_any_dtype(dtype):
                continue
            unsupported.append(column)
        return unsupported

    def _summarize_missing_values(self, dataframe: pd.DataFrame) -> dict[str, int]:
        """Summarize missing values by column."""
        return {column: int(count) for column, count in dataframe.isna().sum().to_dict().items()}

    def _summarize_duplicate_rows(self, dataframe: pd.DataFrame) -> dict[str, int]:
        """Return duplicate-row counts for the dataset."""
        duplicated = dataframe.duplicated()
        return {"row_count": int(duplicated.sum()), "rows": dataframe[duplicated].to_dict(orient="records")}

    def _collect_errors(
        self,
        *,
        dataframe: pd.DataFrame,
        duplicate_columns: list[str],
        missing_headers: list[str],
        unsupported_dtypes: list[str],
    ) -> list[str]:
        """Collect a list of validation errors."""
        errors: list[str] = []
        if dataframe.empty:
            errors.append("Dataset is empty")
        if duplicate_columns:
            errors.append("Duplicate column names detected")
        if missing_headers:
            errors.append("Missing or blank headers detected")
        if unsupported_dtypes:
            errors.append("Unsupported datatypes detected")
        return errors

    def _is_valid_dataset(
        self,
        *,
        dataframe: pd.DataFrame,
        duplicate_columns: list[str],
        missing_headers: list[str],
        unsupported_dtypes: list[str],
    ) -> bool:
        """Return True when the dataset passes the core validation rules."""
        return not dataframe.empty and not duplicate_columns and not missing_headers and not unsupported_dtypes
