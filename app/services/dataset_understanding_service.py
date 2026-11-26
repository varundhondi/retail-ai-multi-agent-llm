"""Service for understanding dataset structure and metadata using pandas only."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from app.core.exceptions import APIException
from app.schemas.understanding import DatasetUnderstandingReport


class DatasetUnderstandingService:
    """Inspect a dataset and return structured metadata for downstream use."""

    def __init__(self) -> None:
        self._target_keywords = {
            "target",
            "label",
            "outcome",
            "class",
            "y",
            "prediction",
            "churn",
            "sales",
            "revenue",
            "profit",
            "conversion",
        }

    def understand_dataset(self, file_path: str | Path) -> DatasetUnderstandingReport:
        """Read a dataset file and return structured metadata."""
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

    def _build_report(self, dataframe: pd.DataFrame) -> DatasetUnderstandingReport:
        """Build a dataset understanding report from a pandas DataFrame."""
        columns = list(dataframe.columns)
        dtypes = {column: str(dtype) for column, dtype in dataframe.dtypes.items()}
        numerical_columns = [column for column in columns if self._is_numeric_column(dataframe[column])]
        categorical_columns = [column for column in columns if self._is_categorical_column(dataframe[column])]
        datetime_columns = [column for column in columns if self._is_datetime_column(dataframe[column])]
        boolean_columns = [column for column in columns if self._is_boolean_column(dataframe[column])]
        possible_targets = self._detect_possible_targets(columns)

        return DatasetUnderstandingReport(
            dataset_name=Path(str(getattr(dataframe, "name", "dataset"))).name if hasattr(dataframe, "name") else "dataset",
            dimensions={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
            columns=columns,
            dtypes=dtypes,
            numerical_columns=numerical_columns,
            categorical_columns=categorical_columns,
            datetime_columns=datetime_columns,
            boolean_columns=boolean_columns,
            possible_target_variables=possible_targets,
            dataset_summary={
                "missing_values": int(dataframe.isna().sum().sum()),
                "duplicate_rows": int(dataframe.duplicated().sum()),
                "unique_values_per_column": {column: int(dataframe[column].nunique(dropna=True)) for column in columns},
            },
            possible_business_domain=self._infer_business_domain(columns, dtypes),
            metadata={
                "index_name": dataframe.index.name,
                "memory_usage_mb": round(float(dataframe.memory_usage(deep=True).sum() / (1024 * 1024)), 2),
            },
        )

    def _is_numeric_column(self, series: pd.Series) -> bool:
        """Return True if a column is numeric."""
        return pd.api.types.is_numeric_dtype(series)

    def _is_categorical_column(self, series: pd.Series) -> bool:
        """Return True if a column is categorical-like."""
        return pd.api.types.is_object_dtype(series) or pd.api.types.is_categorical_dtype(series)

    def _is_datetime_column(self, series: pd.Series) -> bool:
        """Return True if a column is datetime-like."""
        return pd.api.types.is_datetime64_any_dtype(series)

    def _is_boolean_column(self, series: pd.Series) -> bool:
        """Return True if a column is boolean-like."""
        return pd.api.types.is_bool_dtype(series)

    def _detect_possible_targets(self, columns: list[str]) -> list[str]:
        """Infer likely target variables based on naming conventions."""
        normalized = {column.lower().strip() for column in columns}
        return [column for column in columns if column.lower().strip() in self._target_keywords or any(keyword in column.lower() for keyword in self._target_keywords)]

    def _infer_business_domain(self, columns: list[str], dtypes: dict[str, str]) -> str:
        """Infer a probable business domain from column names and dtypes."""
        column_names = " ".join(columns).lower()
        if any(keyword in column_names for keyword in ["customer", "order", "product", "sales", "revenue", "inventory"]):
            return "Retail / Commerce"
        if any(keyword in column_names for keyword in ["stock", "supply", "warehouse", "inventory"]):
            return "Supply Chain"
        if any(keyword in column_names for keyword in ["employee", "salary", "department", "hr"]):
            return "Human Resources"
        if any(keyword in column_names for keyword in ["transaction", "payment", "refund", "channel"]):
            return "Financial Operations"
        return "General Business"
