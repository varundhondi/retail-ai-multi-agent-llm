"""Reusable deterministic helpers for dataset understanding.

These utilities are intentionally independent from FastAPI and can be reused by
agents, services, notebooks, or other analytics components that need to infer
dataset structure and business intent from tabular data.
"""

from __future__ import annotations

from typing import Any

import pandas as pd


def detect_identifier_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return column names that look like identifiers.

    Args:
        dataframe: Input tabular data.

    Returns:
        A list of identifier-like column names.
    """
    matches: list[str] = []
    for column in dataframe.columns:
        normalized = str(column).lower()
        if any(token in normalized for token in {"id", "code", "key", "number"}):
            matches.append(column)
    return matches


def detect_currency_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return columns that are likely monetary amounts.

    Args:
        dataframe: Input tabular data.

    Returns:
        A list of currency-like column names.
    """
    matches: list[str] = []
    for column in dataframe.columns:
        normalized = str(column).lower()
        if pd.api.types.is_numeric_dtype(dataframe[column]) and any(
            token in normalized for token in {"price", "amount", "cost", "revenue", "sales", "profit", "income"}
        ):
            matches.append(column)
    return matches


def detect_percentage_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return columns that are likely percentages or ratios.

    Args:
        dataframe: Input tabular data.

    Returns:
        A list of percentage-like column names.
    """
    matches: list[str] = []
    for column in dataframe.columns:
        normalized = str(column).lower()
        if pd.api.types.is_numeric_dtype(dataframe[column]) and any(
            token in normalized for token in {"pct", "percent", "ratio", "rate", "share"}
        ):
            matches.append(column)
    return matches


def detect_datetime_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return columns that are likely datetime values.

    Args:
        dataframe: Input tabular data.

    Returns:
        A list of datetime-like column names.
    """
    return [column for column in dataframe.columns if pd.api.types.is_datetime64_any_dtype(dataframe[column])]


def detect_likely_target_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return candidate target columns for supervised learning.

    Args:
        dataframe: Input tabular data.

    Returns:
        A list of likely target column names.
    """
    candidates: list[str] = []
    lower_names = {str(column).lower(): column for column in dataframe.columns}

    for key in ["target", "label", "churn", "purchase", "return", "default", "outcome", "status", "conversion", "revenue"]:
        if key in lower_names:
            candidates.append(lower_names[key])

    for column in dataframe.columns:
        normalized = str(column).lower()
        if any(token in normalized for token in {"target", "label", "score", "risk", "amount", "value"}) and column not in candidates:
            candidates.append(column)

    return candidates[:5]


def detect_kpi_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return likely KPI columns based on naming heuristics.

    Args:
        dataframe: Input tabular data.

    Returns:
        A list of likely KPI column names.
    """
    kpis: list[str] = []
    for column in dataframe.columns:
        normalized = str(column).lower()
        if any(token in normalized for token in {"sales", "revenue", "profit", "margin", "count", "amount", "price", "growth", "rate"}):
            kpis.append(column)
    return kpis[:5]


def infer_business_domain(dataframe: pd.DataFrame, metadata: dict[str, Any] | None = None) -> str:
    """Infer the likely business domain using deterministic keywords.

    Args:
        dataframe: Input tabular data.
        metadata: Optional metadata containing a description field.

    Returns:
        A domain label: Retail, Finance, Healthcare, Manufacturing, Marketing, HR, or Generic.
    """
    metadata = metadata or {}
    text = " ".join([str(metadata.get("description", "")), *[str(column).lower() for column in dataframe.columns]]).lower()
    if any(token in text for token in {"retail", "customer", "sales", "product", "purchase", "order", "store"}):
        return "Retail"
    if any(token in text for token in {"finance", "loan", "credit", "revenue", "account", "portfolio", "risk"}):
        return "Finance"
    if any(token in text for token in {"health", "patient", "medical", "clinical", "diagnosis"}):
        return "Healthcare"
    if any(token in text for token in {"manufacturing", "production", "factory", "machine", "inventory"}):
        return "Manufacturing"
    if any(token in text for token in {"marketing", "campaign", "lead", "conversion", "channel"}):
        return "Marketing"
    if any(token in text for token in {"employee", "hr", "salary", "attendance", "performance"}):
        return "HR"
    return "Generic"


def calculate_dataset_complexity(dataframe: pd.DataFrame, validation_issues: list[Any] | None = None) -> int:
    """Calculate a dataset complexity score from 0 to 100.

    Args:
        dataframe: Input tabular data.
        validation_issues: Optional list of validation issue objects.

    Returns:
        A score from 0 to 100.
    """
    score = 20
    score += min(25, dataframe.shape[1] * 4)
    score += min(25, dataframe.shape[0] // 100)
    if validation_issues:
        score += min(20, len(validation_issues) * 5)
    if dataframe.shape[1] >= 10:
        score += 10
    return min(100, score)


def recommend_downstream_analyses(dataframe: pd.DataFrame) -> list[str]:
    """Recommend likely downstream analyses using deterministic column patterns.

    Args:
        dataframe: Input tabular data.

    Returns:
        A list of recommended analysis names.
    """
    analyses: list[str] = []
    columns = {str(column).lower() for column in dataframe.columns}

    if any(token in columns for token in {"sales", "revenue", "profit", "amount", "price"}):
        analyses.append("EDA")
    if any(token in columns for token in {"date", "time", "month", "year", "week"}):
        analyses.append("Forecasting")
    if any(token in columns for token in {"customer", "segment", "region"}):
        analyses.append("Customer Segmentation")
    if any(token in columns for token in {"target", "label", "churn", "purchase", "return", "default", "conversion", "status"}):
        analyses.extend(["Classification", "Regression"])
    if any(token in columns for token in {"risk", "default", "fraud", "claim"}):
        analyses.append("Risk Analysis")
    if any(token in columns for token in {"product", "item", "transaction"}):
        analyses.append("Market Basket Analysis")

    if not analyses:
        analyses.append("EDA")

    return analyses[:6]
