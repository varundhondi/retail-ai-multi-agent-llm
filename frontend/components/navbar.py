"""
Executive Top Navigation Bar component.
"""

from __future__ import annotations

import streamlit as st

from frontend.utils.session_state import get_state


def render_navbar() -> None:
    """Render the sticky executive top header bar."""
    dataset_id = get_state("dataset_id")
    dataset_name = get_state("dataset_name")
    active_workflow_id = get_state("active_workflow_id")

    dataset_badge = (
        f'<span style="background: rgba(0, 229, 255, 0.1); color: #00E5FF; border: 1px solid #00E5FF; padding: 4px 12px; border-radius: 16px; font-size: 12px; font-weight: 600;">📊 Active Dataset: {dataset_name or dataset_id[:8]}</span>'
        if dataset_id
        else '<span style="background: rgba(255, 255, 255, 0.05); color: #9CA3AF; border: 1px solid rgba(255,255,255,0.1); padding: 4px 12px; border-radius: 16px; font-size: 12px;">📁 No Dataset Selected</span>'
    )

    workflow_badge = (
        f'<span style="background: rgba(99, 102, 241, 0.1); color: #6366F1; border: 1px solid #6366F1; padding: 4px 12px; border-radius: 16px; font-size: 12px; font-weight: 600;">🤖 Workflow: {active_workflow_id[:8]}</span>'
        if active_workflow_id
        else ""
    )

    html = (
        '<div style="display: flex; justify-content: space-between; align-items: center; padding: 12px 20px; background: rgba(22, 27, 34, 0.9); border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 20px; border-radius: 8px;">'
        f'<div style="display: flex; align-items: center; gap: 12px;"><span style="font-weight: 700; font-size: 16px; color: #F3F4F6;">Retail Multi-Agent Platform</span>{dataset_badge}{workflow_badge}</div>'
        '<div style="font-size: 12px; color: #10B981; display: flex; align-items: center; gap: 6px;"><span style="display: inline-block; width: 8px; height: 8px; background: #10B981; border-radius: 50%;"></span><span>API Online</span></div>'
        '</div>'
    )
    
    st.markdown(html, unsafe_allow_html=True)
