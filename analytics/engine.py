"""Analytics-layer orchestration utilities."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from time import perf_counter
from typing import Any, Protocol

import pandas as pd

from analytics.categorical import CategoricalAnalyzer
from analytics.correlations import CorrelationAnalyzer
from analytics.distributions import DistributionAnalyzer
from analytics.missing_values import MissingValueAnalyzer
from analytics.outliers import OutlierAnalyzer
from analytics.quality import DataQualityAnalyzer
from analytics.statistics import StatisticsAnalyzer
from analytics.summary import SummaryGenerator
from domain.models.analytics_models import AnalyticsReport, AnalyzerExecutionMetadata
from workflow.state import ExecutionHistoryEntry, WorkflowState


logger = logging.getLogger(__name__)


class AnalyticsAnalyzer(Protocol):
    """Protocol implemented by analytics components orchestrated by the engine."""

    def analyze(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """Analyze a DataFrame and return a structured result."""


class AnalyticsEngine:
    """Coordinate independent analytics analyzers and their unified report.

    The engine has no analytical logic. It validates the input type, invokes
    injected analyzer dependencies, records their execution metadata, isolates
    failures, and delegates final aggregation to :class:`SummaryGenerator`.

    Args:
        analyzers: Optional analyzer overrides keyed by analyzer name. Standard
            analyzers are created by default and supplied entries replace them.
        summary_generator: Optional summary aggregation dependency.
    """

    def __init__(
        self,
        analyzers: Mapping[str, AnalyticsAnalyzer] | None = None,
        summary_generator: SummaryGenerator | None = None,
    ) -> None:
        """Initialize the engine and its injectable dependencies."""
        default_analyzers: dict[str, AnalyticsAnalyzer] = {
            "statistics": StatisticsAnalyzer(),
            "missing_values": MissingValueAnalyzer(),
            "correlations": CorrelationAnalyzer(),
            "outliers": OutlierAnalyzer(),
            "distributions": DistributionAnalyzer(),
            "categorical": CategoricalAnalyzer(),
            "data_quality": DataQualityAnalyzer(),
        }
        if analyzers is not None:
            default_analyzers.update(dict(analyzers))

        self._analyzers = default_analyzers
        self._summary_generator = summary_generator or SummaryGenerator()
        self._report_cache: dict[str, AnalyticsReport] = {}

    def execute(self, state: WorkflowState) -> WorkflowState:
        """Execute analytics engine within a WorkflowState orchestration context.

        Args:
            state: Shared workflow state containing dataset metadata/dataframe.

        Returns:
            Updated workflow state containing state.analytics_report.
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

        cache_key = f"{state.dataset_metadata.get('dataset_id', 'local')}_{df.shape[0]}_{df.shape[1]}"
        if cache_key in self._report_cache:
            logger.info("Retrieved cached AnalyticsReport for dataset key '%s'", cache_key)
            report = self._report_cache[cache_key]
        else:
            report = self.analyze(df)
            self._report_cache[cache_key] = report

        state.analytics_report = report
        state.execution_history.append(
            ExecutionHistoryEntry(
                component_name="AnalyticsEngine",
                status="completed",
                message="Analytics engine completed execution successfully.",
            )
        )
        return state

    def analyze(self, dataframe: pd.DataFrame) -> AnalyticsReport:
        """Run all analytics analyzers and return a unified report.

        A failure in one analyzer is recorded and logged, but does not prevent
        remaining independent analyzers or summary generation from running.

        Args:
            dataframe: Dataset to analyze.

        Returns:
            A typed report containing successful analyzer results, execution
            metadata, recorded errors, and an aggregated summary when available.

        Raises:
            TypeError: If ``dataframe`` is not a pandas DataFrame.
        """
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame input.")

        logger.info(
            "Starting analytics engine execution",
            extra={"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        )
        analyzer_results: dict[str, dict[str, Any]] = {}
        execution_metadata: dict[str, AnalyzerExecutionMetadata] = {}
        errors: dict[str, str] = {}

        for analyzer_name, analyzer in self._analyzers.items():
            self._execute_analyzer(
                analyzer_name,
                analyzer,
                dataframe,
                analyzer_results,
                execution_metadata,
                errors,
            )

        summary = self._generate_summary(
            analyzer_results, execution_metadata, errors
        )
        report = AnalyticsReport(
            input_dimensions={
                "rows": int(dataframe.shape[0]),
                "columns": int(dataframe.shape[1]),
            },
            analyzer_results=analyzer_results,
            execution_metadata=execution_metadata,
            errors=errors,
            summary=summary,
        )
        logger.info(
            "Completed analytics engine execution",
            extra={
                "successful_analyzers": len(analyzer_results),
                "failed_components": len(errors),
            },
        )
        return report

    def _execute_analyzer(
        self,
        analyzer_name: str,
        analyzer: AnalyticsAnalyzer,
        dataframe: pd.DataFrame,
        analyzer_results: dict[str, dict[str, Any]],
        execution_metadata: dict[str, AnalyzerExecutionMetadata],
        errors: dict[str, str],
    ) -> None:
        """Execute one analyzer while isolating and recording any failure."""
        started_at = perf_counter()
        try:
            result = analyzer.analyze(dataframe)
            if not isinstance(result, Mapping):
                raise TypeError("Analyzer output must be a mapping.")
            analyzer_results[analyzer_name] = dict(result)
            execution_metadata[analyzer_name] = AnalyzerExecutionMetadata(
                status="completed",
                execution_time_seconds=perf_counter() - started_at,
            )
            logger.info(
                "Analytics analyzer completed",
                extra={
                    "analyzer": analyzer_name,
                    "execution_time_seconds": execution_metadata[analyzer_name].execution_time_seconds,
                },
            )
        except Exception as exc:  # pragma: no cover - defensive orchestration boundary
            execution_time = perf_counter() - started_at
            error_message = f"{type(exc).__name__}: {exc}"
            errors[analyzer_name] = error_message
            execution_metadata[analyzer_name] = AnalyzerExecutionMetadata(
                status="failed",
                execution_time_seconds=execution_time,
                error=error_message,
            )
            logger.exception(
                "Analytics analyzer failed",
                extra={
                    "analyzer": analyzer_name,
                    "execution_time_seconds": execution_time,
                },
            )

    def _generate_summary(
        self,
        analyzer_results: Mapping[str, dict[str, Any]],
        execution_metadata: dict[str, AnalyzerExecutionMetadata],
        errors: dict[str, str],
    ) -> dict[str, Any] | None:
        """Generate the final summary while isolating summary-generation failures."""
        started_at = perf_counter()
        component_name = "summary_generator"
        try:
            summary = self._summary_generator.generate(analyzer_results)
            if not isinstance(summary, Mapping):
                raise TypeError("Summary generator output must be a mapping.")
            execution_metadata[component_name] = AnalyzerExecutionMetadata(
                status="completed",
                execution_time_seconds=perf_counter() - started_at,
            )
            logger.info(
                "Analytics summary generation completed",
                extra={
                    "execution_time_seconds": execution_metadata[component_name].execution_time_seconds,
                },
            )
            return dict(summary)
        except Exception as exc:  # pragma: no cover - defensive orchestration boundary
            execution_time = perf_counter() - started_at
            error_message = f"{type(exc).__name__}: {exc}"
            errors[component_name] = error_message
            execution_metadata[component_name] = AnalyzerExecutionMetadata(
                status="failed",
                execution_time_seconds=execution_time,
                error=error_message,
            )
            logger.exception(
                "Analytics summary generation failed",
                extra={"execution_time_seconds": execution_time},
            )
            return None
