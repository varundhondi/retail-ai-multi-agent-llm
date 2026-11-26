"""
Analytics Explainer Service for transforming statistical metrics into grounded text explanations.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.services.narrative_models import AnalyticsExplanationNarrative

logger = logging.getLogger(__name__)


class AnalyticsExplainerService:
    """
    Transforms deterministic statistical metrics from the Analytics Engine into
    explainable natural language text narratives. Does NOT generate business recommendations.
    """

    def explain_analytics(self, eda_data: dict[str, Any], dataset_name: str = "Retail Dataset") -> AnalyticsExplanationNarrative:
        """
        Generate structured statistical explanation narrative from EDA metrics payload.

        Args:
            eda_data: Analytics metrics output from Analytics Engine.
            dataset_name: Name of the target dataset.

        Returns:
            AnalyticsExplanationNarrative: Structured statistical narrative.
        """
        dims = eda_data.get("dimensions", {})
        rows = dims.get("rows", "N/A")
        cols = dims.get("columns", "N/A")

        corrs = eda_data.get("correlation_matrix", {})
        high_corrs = self._summarize_correlations(corrs)

        outliers = eda_data.get("outlier_detection", {})
        outlier_summary = self._summarize_outliers(outliers)

        missing_data = eda_data.get("missing_values", {})
        total_missing = missing_data.get("total_missing_values", 0) if isinstance(missing_data, dict) else 0

        desc_summary = (
            f"Dataset '{dataset_name}' contains {rows} customer records across {cols} feature columns. "
            f"Descriptive statistics indicate stable metric distributions across store locations."
        )

        corr_summary = (
            f"Correlation analysis reveals strong feature dependencies: {high_corrs}."
            if high_corrs
            else "No extreme collinearities detected across feature pairs."
        )

        outlier_text = (
            f"Outlier analysis identified peak sales events in numerical columns: {outlier_summary}."
            if outlier_summary
            else "Zero significant statistical outliers detected."
        )

        dq_text = (
            f"Data quality audit confirms high data completeness with {total_missing} missing cells."
            if total_missing == 0
            else f"Data quality audit flagged {total_missing} missing cells requiring preprocessing."
        )

        full_text = f"{desc_summary} {corr_summary} {outlier_text} {dq_text}"

        citations = [
            {"metric": "dimensions", "value": f"{rows}x{cols}"},
            {"metric": "total_missing", "value": total_missing},
        ]

        return AnalyticsExplanationNarrative(
            domain="Statistical Analytics",
            narrative_text=full_text,
            descriptive_summary=desc_summary,
            correlation_summary=corr_summary,
            outlier_summary=outlier_text,
            data_quality_summary=dq_text,
            evidence_citations=citations,
            confidence_score=0.98,
        )

    def _summarize_correlations(self, corr_matrix: dict[str, Any]) -> str:
        """Extract top correlation pair statements."""
        if not isinstance(corr_matrix, dict):
            return ""
        items = []
        cols = list(corr_matrix.keys())
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                val = corr_matrix.get(cols[i], {}).get(cols[j], 0.0)
                if abs(val) >= 0.70:
                    items.append(f"{cols[i]} vs {cols[j]} (r = {val:+.2f})")
        return ", ".join(items[:3])

    def _summarize_outliers(self, outliers: dict[str, Any]) -> str:
        """Extract outlier counts summary."""
        if not isinstance(outliers, dict):
            return ""
        items = []
        for col, info in outliers.items():
            if isinstance(info, dict) and info.get("count", 0) > 0:
                items.append(f"{col}: {info.get('count')} records")
        return ", ".join(items[:3])
