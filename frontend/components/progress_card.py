"""
Reusable Live Agent Progress & Execution Card component.
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from frontend.utils.helpers import format_percentage, get_confidence_badge_color


def render_agent_progress_card(
    agent_name: str,
    role: str,
    status: str = "IDLE",
    progress_pct: int = 0,
    current_task: str = "Awaiting execution signal...",
    confidence_score: float | None = None,
    findings: list[str] | None = None,
    icon: str = "🤖",
    badge_color: str = "#00E5FF",
) -> None:
    """
    Render a live execution card for a specialized AI Agent.

    Args:
        agent_name: Display name of the agent (e.g. Data Analyst Agent).
        role: Operational domain role description.
        status: Execution status ('IDLE', 'RUNNING', 'COMPLETED', 'FAILED').
        progress_pct: Progress percentage (0 to 100).
        current_task: Description of current task being executed.
        confidence_score: Confidence rating percentage (0.0 to 1.0 or 0 to 100).
        findings: List of key agent findings/insights.
        icon: Emoji/Icon representing the agent.
        badge_color: Hex color accent for the agent.
    """
    status_lower = status.lower()
    badge_css = "badge-running"
    if status_lower in {"completed", "done", "fused"}:
        badge_css = "badge-completed"
    elif status_lower in {"error", "failed"}:
        badge_css = "badge-error"
    elif status_lower == "idle":
        badge_css = "badge-warning"

    conf_badge_html = ""
    if confidence_score is not None:
        conf_color = get_confidence_badge_color(confidence_score)
        conf_str = format_percentage(confidence_score)
        conf_badge_html = f'<span style="background: rgba(255,255,255,0.05); color: {conf_color}; border: 1px solid {conf_color}; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600;">Confidence: {conf_str}</span>'

    findings_html = ""
    if findings:
        bullet_items = "".join([f"<li style='margin-bottom: 4px; font-size: 12px; color: #D1D5DB;'>{item}</li>" for item in findings[:3]])
        findings_html = (
            '<div style="margin-top: 10px; padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.08);">'
            '<div style="font-size: 11px; font-weight: 600; color: #9CA3AF; text-transform: uppercase; margin-bottom: 4px;">Key Agent Insights</div>'
            f'<ul style="margin: 0; padding-left: 18px;">{bullet_items}</ul>'
            '</div>'
        )

    html = (
        f'<div class="glass-card" style="border-left: 4px solid {badge_color};">'
        '<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">'
        f'<div style="display: flex; align-items: center; gap: 8px;"><span style="font-size: 20px;">{icon}</span><div><div style="font-weight: 700; font-size: 15px; color: #F3F4F6;">{agent_name}</div><div style="font-size: 12px; color: #9CA3AF;">{role}</div></div></div>'
        f'<span class="badge {badge_css}">{status}</span>'
        '</div>'
        '<div style="margin-top: 10px; margin-bottom: 6px;">'
        f'<div style="display: flex; justify-content: space-between; font-size: 12px; color: #9CA3AF; margin-bottom: 4px;"><span>Current Task: <strong style="color: #F3F4F6;">{current_task}</strong></span>{conf_badge_html}</div>'
        f'<div style="background: rgba(255,255,255,0.08); border-radius: 4px; height: 6px; width: 100%; overflow: hidden;"><div style="background: linear-gradient(90deg, {badge_color}, #00E5FF); height: 100%; width: {progress_pct}%; transition: width 0.4s ease;"></div></div>'
        '</div>'
        f'{findings_html}'
        '</div>'
    )
    
    st.markdown(html, unsafe_allow_html=True)
