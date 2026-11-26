"""Aggregation utilities for analytics analyzer outputs."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any


logger = logging.getLogger(__name__)


class SummaryGenerator:
    """Aggregate precomputed analytics outputs into a structured summary.

    This class intentionally performs no statistical computation. It only
    extracts, organizes, and presents information already produced by the
    specialized analytics analyzers.
    """

    _EXPECTED_ANALYZERS: tuple[str, ...] = (
        "statistics",
        "missing_values",
        "correlations",
        "outliers",
        "data_quality",
    )
    _ALIASES: dict[str, tuple[str, ...]] = {
        "statistics": ("statistics", "statistics_analysis"),
        "missing_values": ("missing_values", "missing_value", "missing_value_analysis"),
        "correlations": ("correlations", "correlation", "correlation_analysis"),
        "outliers": ("outliers", "outlier", "outlier_analysis"),
        "data_quality": ("data_quality", "quality", "quality_analysis"),
    }

    def generate(self, analyzer_outputs: Mapping[str, Any]) -> dict[str, Any]:
        """Create an analytics summary from existing analyzer reports.

        Args:
            analyzer_outputs: Mapping of analyzer names to their structured
                outputs. Standard names are ``statistics``, ``missing_values``,
                ``correlations``, ``outliers``, and ``data_quality``; common
                aliases are accepted for orchestration flexibility.

        Returns:
            A structured summary containing executive, dataset, analyzer, and
            overall views. Every metric originates from an input analyzer report.

        Raises:
            TypeError: If ``analyzer_outputs`` is not a mapping.
            RuntimeError: If summary aggregation cannot be completed.
        """
        if not isinstance(analyzer_outputs, Mapping):
            raise TypeError("Expected a mapping of analytics analyzer outputs.")

        logger.info(
            "Starting analytics summary generation",
            extra={"provided_analyzer_outputs": len(analyzer_outputs)},
        )
        try:
            normalized_outputs = self._normalize_outputs(analyzer_outputs)
            summaries = {
                analyzer: self._extract_summary(output)
                for analyzer, output in normalized_outputs.items()
            }
            additional_summaries = self._extract_additional_summaries(analyzer_outputs)
            available_analyzers = [
                analyzer for analyzer, output in normalized_outputs.items() if output is not None
            ]
            missing_analyzers = [
                analyzer for analyzer in self._EXPECTED_ANALYZERS if analyzer not in available_analyzers
            ]

            report = {
                "executive_analytics_summary": self._build_executive_summary(
                    summaries, available_analyzers, missing_analyzers
                ),
                "dataset_overview": self._build_dataset_overview(summaries),
                "statistics_summary": summaries["statistics"],
                "missing_value_summary": summaries["missing_values"],
                "correlation_summary": summaries["correlations"],
                "outlier_summary": summaries["outliers"],
                "data_quality_summary": summaries["data_quality"],
                "overall_analytics_summary": {
                    "available_analyzers": available_analyzers,
                    "missing_expected_analyzers": missing_analyzers,
                    "analyzer_summaries": summaries,
                    "additional_analyzer_summaries": additional_summaries,
                },
            }
            logger.info(
                "Completed analytics summary generation",
                extra={
                    "available_analyzers": len(available_analyzers),
                    "missing_analyzers": len(missing_analyzers),
                },
            )
            return report
        except Exception as exc:  # pragma: no cover - defensive boundary
            logger.exception("Analytics summary generation failed", exc_info=exc)
            raise RuntimeError("Failed to generate analytics summary") from exc

    def analyze(self, analyzer_outputs: Mapping[str, Any]) -> dict[str, Any]:
        """Generate a summary through the common analyzer interface.

        Args:
            analyzer_outputs: Mapping of structured analyzer outputs.

        Returns:
            The aggregated analytics summary.
        """
        return self.generate(analyzer_outputs)

    def _normalize_outputs(self, analyzer_outputs: Mapping[str, Any]) -> dict[str, Mapping[str, Any] | None]:
        """Resolve supported aliases into canonical analyzer output names."""
        normalized: dict[str, Mapping[str, Any] | None] = {}
        for analyzer, aliases in self._ALIASES.items():
            output = next((analyzer_outputs.get(alias) for alias in aliases if alias in analyzer_outputs), None)
            if output is not None and not isinstance(output, Mapping):
                raise TypeError(f"Output for '{analyzer}' must be a mapping.")
            normalized[analyzer] = output
        return normalized

    def _extract_summary(self, output: Mapping[str, Any] | None) -> dict[str, Any] | None:
        """Return a shallow copy of an analyzer summary, if present."""
        if output is None:
            return None
        summary = output.get("summary")
        if summary is None:
            summary = output.get("dataset_statistics")
        if summary is None:
            return None
        if not isinstance(summary, Mapping):
            raise TypeError("Analyzer summary must be a mapping when provided.")
        return dict(summary)

    def _extract_additional_summaries(self, analyzer_outputs: Mapping[str, Any]) -> dict[str, dict[str, Any] | None]:
        """Extract summaries from non-core analyzer outputs without interpreting them."""
        consumed_keys = {alias for aliases in self._ALIASES.values() for alias in aliases}
        additional: dict[str, dict[str, Any] | None] = {}
        for name, output in analyzer_outputs.items():
            if name in consumed_keys:
                continue
            if output is not None and not isinstance(output, Mapping):
                raise TypeError(f"Output for '{name}' must be a mapping.")
            additional[str(name)] = self._extract_summary(output)
        return additional

    def _build_executive_summary(
        self,
        summaries: Mapping[str, dict[str, Any] | None],
        available_analyzers: list[str],
        missing_analyzers: list[str],
    ) -> dict[str, Any]:
        """Organize selected precomputed highlights for executive consumption."""
        quality_summary = summaries["data_quality"] or {}
        missing_summary = summaries["missing_values"] or {}
        correlation_summary = summaries["correlations"] or {}
        outlier_summary = summaries["outliers"] or {}
        return {
            "available_analyzers": available_analyzers,
            "missing_expected_analyzers": missing_analyzers,
            "dataset_health": {
                "overall_dataset_health_score": quality_summary.get("overall_dataset_health_score"),
                "quality_classification": quality_summary.get("quality_classification"),
            },
            "missing_data": {
                "total_missing_values": missing_summary.get("total_missing_values"),
                "missing_data_score": missing_summary.get("missing_data_score"),
            },
            "correlation_findings": {
                "highly_correlated_pair_counts": correlation_summary.get("highly_correlated_pair_counts"),
                "most_influential_feature": correlation_summary.get("most_influential_feature"),
            },
            "outlier_findings": {
                "method_outlier_counts": outlier_summary.get("method_outlier_counts"),
                "method_columns_with_outliers": outlier_summary.get("method_columns_with_outliers"),
            },
        }

    def _build_dataset_overview(self, summaries: Mapping[str, dict[str, Any] | None]) -> dict[str, Any] | None:
        """Return precomputed dataset overview fields without recalculation."""
        statistics_summary = summaries["statistics"]
        if statistics_summary is not None:
            return dict(statistics_summary)
        quality_summary = summaries["data_quality"]
        if quality_summary is not None:
            return {
                key: quality_summary.get(key)
                for key in ("total_rows", "total_columns", "total_cells")
                if key in quality_summary
            }
        return None

