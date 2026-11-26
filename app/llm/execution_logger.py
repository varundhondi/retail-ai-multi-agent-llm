"""
Execution logger for structured auditing of LLM Intelligence Pipeline runs.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from app.llm.execution_state import StageExecutionRecord

logger = logging.getLogger("app.llm.pipeline")


class ExecutionLogger:
    """
    Audit logger that records stage execution metrics, latency, validation checks,
    retries, and provider parameters for LLM pipeline runs.
    """

    def __init__(self, dataset_id: str | None = None, workflow_id: str | None = None) -> None:
        """Initialize ExecutionLogger with scope identifiers."""
        self.dataset_id = dataset_id
        self.workflow_id = workflow_id
        self._history: list[dict[str, Any]] = []

    def log_stage_start(self, stage_name: str, provider: str, model: str) -> None:
        """Log the start of a pipeline stage."""
        record = {
            "event": "stage_start",
            "stage_name": stage_name,
            "provider": provider,
            "model": model,
            "dataset_id": self.dataset_id,
            "workflow_id": self.workflow_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._history.append(record)
        logger.info(f"[{stage_name}] Started stage execution with provider '{provider}' ({model})")

    def log_stage_success(self, stage_record: StageExecutionRecord, provider: str, model: str) -> None:
        """Log the successful completion and validation of a stage."""
        record = {
            "event": "stage_success",
            "stage_name": stage_record.stage_name,
            "provider": provider,
            "model": model,
            "latency_ms": stage_record.latency_ms,
            "attempts": stage_record.attempts,
            "validation_passed": stage_record.validation_passed,
            "dataset_id": self.dataset_id,
            "workflow_id": self.workflow_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._history.append(record)
        logger.info(
            f"[{stage_record.stage_name}] Completed successfully in {stage_record.latency_ms:.1f}ms "
            f"(Attempts: {stage_record.attempts}, Validated: {stage_record.validation_passed})"
        )

    def log_stage_failure(self, stage_name: str, error: str, attempt: int, will_retry: bool) -> None:
        """Log a stage failure or retry attempt."""
        record = {
            "event": "stage_failure",
            "stage_name": stage_name,
            "error": error,
            "attempt": attempt,
            "will_retry": will_retry,
            "dataset_id": self.dataset_id,
            "workflow_id": self.workflow_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._history.append(record)
        action = "Retrying stage..." if will_retry else "Stage execution aborted."
        logger.warning(f"[{stage_name}] Attempt #{attempt} failed: {error}. {action}")

    def get_audit_trail(self) -> list[dict[str, Any]]:
        """Return full structured audit trail of logged events."""
        return self._history.copy()
