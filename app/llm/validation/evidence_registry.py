"""
Central registry storing empirical facts and verified evidence metrics.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


class EvidenceRegistry:
    """
    Registry for storing and indexing verified empirical evidence metrics produced by
    the Analytics Engine and Multi-Agent Framework.
    """

    def __init__(self) -> None:
        """Initialize empty evidence registry data stores."""
        self._dataset_evidence: dict[str, dict[str, Any]] = {}
        self._workflow_evidence: dict[str, dict[str, Any]] = {}
        self._evidence_items: dict[str, dict[str, Any]] = {}
        self._agent_evidence: dict[str, list[dict[str, Any]]] = {}

    def register_evidence(
        self,
        evidence_id: str,
        metric_key: str,
        metric_value: Any,
        source_agent: str,
        dataset_id: str | None = None,
        workflow_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Register a verified empirical evidence metric item.

        Args:
            evidence_id: Unique evidence item UUID/key.
            metric_key: Name of the metric (e.g. 'sales_promo_corr').
            metric_value: Empirical numerical or factual value (e.g. 0.84, 1000).
            source_agent: Module or agent that verified the metric.
            dataset_id: Optional associated dataset ID.
            workflow_id: Optional associated workflow ID.
            metadata: Optional metadata dictionary.
        """
        item = {
            "evidence_id": evidence_id,
            "metric_key": metric_key,
            "metric_value": metric_value,
            "source_agent": source_agent,
            "dataset_id": dataset_id,
            "workflow_id": workflow_id,
            "metadata": metadata or {},
        }

        self._evidence_items[evidence_id] = item

        if dataset_id:
            if dataset_id not in self._dataset_evidence:
                self._dataset_evidence[dataset_id] = {}
            self._dataset_evidence[dataset_id][metric_key] = metric_value

        if workflow_id:
            if workflow_id not in self._workflow_evidence:
                self._workflow_evidence[workflow_id] = {}
            self._workflow_evidence[workflow_id][metric_key] = metric_value

        agent_key = source_agent.lower()
        if agent_key not in self._agent_evidence:
            self._agent_evidence[agent_key] = []
        self._agent_evidence[agent_key].append(item)

        logger.debug(f"Registered evidence '{evidence_id}' [{metric_key}={metric_value}] from '{source_agent}'")

    def get_by_evidence_id(self, evidence_id: str) -> dict[str, Any] | None:
        """Lookup evidence item by evidence_id."""
        return self._evidence_items.get(evidence_id)

    def get_by_dataset_id(self, dataset_id: str) -> dict[str, Any]:
        """Lookup all metrics registered for a dataset_id."""
        return self._dataset_evidence.get(dataset_id, {})

    def get_by_workflow_id(self, workflow_id: str) -> dict[str, Any]:
        """Lookup all metrics registered for a workflow_id."""
        return self._workflow_evidence.get(workflow_id, {})

    def get_by_agent_name(self, agent_name: str) -> list[dict[str, Any]]:
        """Lookup all evidence items submitted by a specific agent."""
        return self._agent_evidence.get(agent_name.lower(), [])

    def get_all_grounded_numbers(self, dataset_id: str | None = None, workflow_id: str | None = None) -> set[float]:
        """
        Extract set of all valid numerical values in evidence for hallucination checking.

        Args:
            dataset_id: Optional dataset scope filter.
            workflow_id: Optional workflow scope filter.

        Returns:
            set[float]: Set of verified numerical values.
        """
        numbers: set[float] = set()

        items_to_scan = list(self._evidence_items.values())
        if dataset_id and dataset_id in self._dataset_evidence:
            items_to_scan = [i for i in items_to_scan if i.get("dataset_id") == dataset_id]
        elif workflow_id and workflow_id in self._workflow_evidence:
            items_to_scan = [i for i in items_to_scan if i.get("workflow_id") == workflow_id]

        for item in items_to_scan:
            val = item.get("metric_value")
            if isinstance(val, (int, float)):
                numbers.add(float(val))
            elif isinstance(val, str):
                import re
                for num_str in re.findall(r"[-+]?\d*\.\d+|\d+", val):
                    try:
                        numbers.add(float(num_str))
                    except ValueError:
                        pass
        return numbers
