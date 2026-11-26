"""Lightweight memory module for dataset understanding.

This module provides a simple, dependency-light persistence layer for the
DatasetUnderstandingAgent. It stores the current profile snapshot and can be
replaced later by a shared LangGraph or external-memory implementation without
changing the agent interface.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any


class DatasetUnderstandingMemory:
    """A lightweight in-memory store for dataset understanding state."""

    def __init__(self) -> None:
        """Initialize an empty memory store."""
        self._state: dict[str, Any] = {
            "dataset_profile": None,
            "business_domain": None,
            "column_classifications": {},
            "recommended_analyses": [],
            "target_candidates": [],
        }

    def save(self, key: str, value: Any) -> None:
        """Persist a single value into the memory store.

        Args:
            key: Memory key such as ``dataset_profile`` or ``business_domain``.
            value: Value to store.
        """
        if key not in self._state:
            raise KeyError(f"Unsupported memory key: {key}")
        self._state[key] = deepcopy(value)

    def load(self, key: str) -> Any:
        """Load a previously stored value.

        Args:
            key: Memory key to retrieve.

        Returns:
            The stored value, or ``None`` if not set.
        """
        if key not in self._state:
            raise KeyError(f"Unsupported memory key: {key}")
        return deepcopy(self._state[key])

    def clear(self) -> None:
        """Clear all stored values and reset the memory to defaults."""
        self._state = {
            "dataset_profile": None,
            "business_domain": None,
            "column_classifications": {},
            "recommended_analyses": [],
            "target_candidates": [],
        }

    def update(self, updates: dict[str, Any]) -> None:
        """Update multiple memory keys in one step.

        Args:
            updates: A mapping of memory keys to values.
        """
        for key, value in updates.items():
            self.save(key, value)

    def snapshot(self) -> dict[str, Any]:
        """Return a deep-copied snapshot of the current memory state."""
        return deepcopy(self._state)
