"""
Centralized manager for Streamlit application session state.
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from frontend.utils.constants import DEFAULT_API_BASE_URL


def init_session_state() -> None:
    """Initialize default state keys in st.session_state if missing."""
    defaults: dict[str, Any] = {
        "api_base_url": DEFAULT_API_BASE_URL,
        "dataset_id": None,
        "stored_path": None,
        "dataset_name": None,
        "dataset_metadata": None,
        "validation_report": None,
        "understanding_report": None,
        "eda_report": None,
        "active_workflow_id": None,
        "workflow_status": None,
        "executive_report": None,
        "active_page": "Home",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_state(key: str, default: Any = None) -> Any:
    """Retrieve a value from st.session_state cleanly."""
    return st.session_state.get(key, default)


def set_state(key: str, value: Any) -> None:
    """Set a value in st.session_state."""
    st.session_state[key] = value


def set_active_dataset(dataset_id: str, stored_path: str, dataset_name: str, metadata: dict[str, Any] | None = None) -> None:
    """Register an active dataset into session state."""
    st.session_state["dataset_id"] = dataset_id
    st.session_state["stored_path"] = stored_path
    st.session_state["dataset_name"] = dataset_name
    if metadata:
        st.session_state["dataset_metadata"] = metadata


def set_active_workflow(workflow_id: str, status_payload: dict[str, Any] | None = None) -> None:
    """Register an active workflow execution into session state."""
    st.session_state["active_workflow_id"] = workflow_id
    if status_payload:
        st.session_state["workflow_status"] = status_payload


def clear_dataset_state() -> None:
    """Clear all dataset-related session state keys."""
    keys_to_clear = [
        "dataset_id",
        "stored_path",
        "dataset_name",
        "dataset_metadata",
        "validation_report",
        "understanding_report",
        "eda_report",
        "active_workflow_id",
        "workflow_status",
        "executive_report",
    ]
    for key in keys_to_clear:
        st.session_state[key] = None
