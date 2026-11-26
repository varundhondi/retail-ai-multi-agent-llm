"""Deterministic dataset understanding agent.

This module infers dataset characteristics, likely business domain, candidate
analysis targets, and recommended downstream analyses using deterministic
heuristics over pandas data and optional validation metadata.
"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from agents.base_agent import BaseAgent
from domain.models.dataset_profile_models import DatasetProfile
from workflow.state import WorkflowState

logger = logging.getLogger(__name__)


class DatasetUnderstandingAgent(BaseAgent):
    """Infer a structured profile for a dataset without using any LLMs."""

    def __init__(self) -> None:
        """Initialize the agent with BaseAgent defaults."""
        super().__init__(
            agent_id="dataset_understanding_agent",
            agent_name="DatasetUnderstandingAgent",
            description="Infers dataset profile, candidate targets, KPIs, and domain.",
            version="1.0.0",
        )

    def process(self, state: WorkflowState) -> DatasetProfile:
        """Execute dataset understanding as a standard BaseAgent step.

        Args:
            state: Shared workflow state containing dataset metadata/dataframe.

        Returns:
            A DatasetProfile instance.
        """
        df = state.dataset_metadata.get("dataframe")
        if df is None or not isinstance(df, pd.DataFrame):
            file_path = state.dataset_metadata.get("file_path") or state.dataset_metadata.get("storage_path")
            if file_path:
                if str(file_path).endswith(".csv"):
                    df = pd.read_csv(file_path)
                elif str(file_path).endswith((".xls", ".xlsx")):
                    df = pd.read_excel(file_path)

        if df is None or not isinstance(df, pd.DataFrame):
            raise ValueError("No valid DataFrame or dataset file path found in dataset_metadata.")

        dataset_name = state.dataset_metadata.get("dataset_name", "dataset")
        profile = self.build_profile(
            dataframe=df,
            validation_report=state.validation_report,
            dataset_metadata=state.dataset_metadata,
            dataset_name=dataset_name,
        )
        state.dataset_profile = profile
        return profile

    def build_profile(
        self,
        dataframe: pd.DataFrame,
        validation_report: Any | None,
        dataset_metadata: dict[str, Any] | None = None,
        dataset_name: str = "dataset",
    ) -> DatasetProfile:
        """Build a structured dataset profile from a DataFrame and optional metadata.

        Args:
            dataframe: The input dataset.
            validation_report: Optional validation report object.
            dataset_metadata: Optional metadata dictionary.
            dataset_name: Logical name for the dataset.

        Returns:
            A DatasetProfile instance.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("dataframe must be a pandas DataFrame")

        metadata = dataset_metadata or {}
        column_categorization = self._categorize_columns(dataframe)
        candidate_target_columns = self._infer_target_columns(dataframe)
        candidate_kpi_columns = self._infer_kpi_columns(dataframe)
        primary_business_entities = self._infer_business_entities(dataframe)
        recommended_analyses = self._infer_recommended_analyses(dataframe, metadata)
        domain = self._infer_domain(dataframe, metadata)
        complexity_score = self._compute_complexity_score(dataframe, validation_report)
        analysis_readiness_score = self._compute_analysis_readiness_score(dataframe, validation_report)

        profile = DatasetProfile(
            dataset_name=dataset_name,
            dataset_dimensions={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
            domain=domain,
            column_categorization=column_categorization,
            candidate_target_columns=candidate_target_columns,
            candidate_kpi_columns=candidate_kpi_columns,
            primary_business_entities=primary_business_entities,
            recommended_analyses=recommended_analyses,
            complexity_score=complexity_score,
            analysis_readiness_score=analysis_readiness_score,
            notes=self._build_notes(dataframe, validation_report, metadata),
        )
        self.logger.info("Dataset profile built", extra={"dataset_name": dataset_name, "domain": domain})
        return profile

    def _categorize_columns(self, dataframe: pd.DataFrame) -> dict[str, list[str]]:
        """Categorize each column into a high-level business-friendly type."""
        categories: dict[str, list[str]] = {
            "Numerical": [],
            "Categorical": [],
            "Datetime": [],
            "Boolean": [],
            "Identifier": [],
            "Currency": [],
            "Percentage": [],
        }

        for column in dataframe.columns:
            series = dataframe[column]
            normalized_name = str(column).lower()
            if any(token in normalized_name for token in {"id", "code", "key", "number"}):
                categories["Identifier"].append(column)
            elif pd.api.types.is_bool_dtype(series):
                categories["Boolean"].append(column)
            elif pd.api.types.is_datetime64_any_dtype(series):
                categories["Datetime"].append(column)
            elif pd.api.types.is_numeric_dtype(series):
                if any(token in normalized_name for token in {"price", "amount", "cost", "revenue", "sales", "profit", "income"}):
                    categories["Currency"].append(column)
                elif any(token in normalized_name for token in {"pct", "percent", "ratio", "rate", "share"}):
                    categories["Percentage"].append(column)
                else:
                    categories["Numerical"].append(column)
            else:
                categories["Categorical"].append(column)

        return {key: value for key, value in categories.items() if value}

    def _infer_target_columns(self, dataframe: pd.DataFrame) -> list[str]:
        """Infer likely target columns for predictive modeling."""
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

    def _infer_kpi_columns(self, dataframe: pd.DataFrame) -> list[str]:
        """Infer likely KPI columns based on column naming patterns."""
        kpis: list[str] = []
        for column in dataframe.columns:
            normalized = str(column).lower()
            if any(token in normalized for token in {"sales", "revenue", "profit", "margin", "count", "amount", "price", "growth", "rate"}):
                kpis.append(column)
        return kpis[:5]

    def _infer_business_entities(self, dataframe: pd.DataFrame) -> list[str]:
        """Infer likely business entities from column naming patterns."""
        entities: list[str] = []
        for column in dataframe.columns:
            normalized = str(column).lower()
            if any(token in normalized for token in {"customer", "product", "order", "invoice", "transaction", "employee", "patient", "account", "campaign"}):
                entities.append(column)
        return entities[:5]

    def _infer_recommended_analyses(self, dataframe: pd.DataFrame, metadata: dict[str, Any]) -> list[str]:
        """Choose downstream analyses based on column patterns and metadata."""
        analyses: list[str] = []
        columns = {str(column).lower() for column in dataframe.columns}

        if any(token in columns for token in {"sales", "revenue", "profit", "amount", "price"}):
            analyses.append("EDA")
        if any(token in columns for token in {"date", "time", "month", "year", "week"}):
            analyses.append("Forecasting")
        if any(token in columns for token in {"customer", "segment", "region"}):
            analyses.append("Customer Segmentation")
        if self._has_prediction_signal(columns):
            analyses.append("Classification")
            analyses.append("Regression")
        if any(token in columns for token in {"risk", "default", "fraud", "claim"}):
            analyses.append("Risk Analysis")
        if any(token in columns for token in {"product", "item", "transaction"}):
            analyses.append("Market Basket Analysis")

        if not analyses:
            analyses.append("EDA")

        return analyses[:6]

    def _infer_domain(self, dataframe: pd.DataFrame, metadata: dict[str, Any]) -> str:
        """Infer the likely business domain using keyword heuristics."""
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

    def _compute_complexity_score(self, dataframe: pd.DataFrame, validation_report: Any | None) -> int:
        """Compute a relative complexity score from 0 to 100."""
        score = 20
        score += min(25, dataframe.shape[1] * 4)
        score += min(25, dataframe.shape[0] // 100)
        if validation_report is not None:
            score += min(20, len(getattr(validation_report, "issues", [])) * 5)
        if dataframe.shape[1] >= 10:
            score += 10
        return min(100, score)

    def _compute_analysis_readiness_score(self, dataframe: pd.DataFrame, validation_report: Any | None) -> int:
        """Compute a readiness score from 0 to 100."""
        score = 100
        score -= min(30, dataframe.shape[1] * 2)
        if validation_report is not None:
            score -= min(30, len(getattr(validation_report, "issues", [])) * 5)
        if dataframe.shape[0] < 50:
            score -= 10
        return max(0, min(100, score))

    def _build_notes(self, dataframe: pd.DataFrame, validation_report: Any | None, metadata: dict[str, Any]) -> list[str]:
        """Build a short list of notes for downstream users."""
        notes: list[str] = []
        if metadata.get("description"):
            notes.append(f"Source description: {metadata['description']}")
        if validation_report is not None:
            notes.append("Validation report available")
        if dataframe.shape[0] < 100:
            notes.append("Dataset is relatively small for advanced modeling")
        return notes

    def _has_prediction_signal(self, columns: set[str]) -> bool:
        """Return True when the columns suggest a predictive modeling goal."""
        targets = {"target", "label", "churn", "purchase", "return", "default", "conversion", "status"}
        return bool(targets & columns)
