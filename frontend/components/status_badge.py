"""
Reusable Status Badge component.
"""

from __future__ import annotations

import streamlit as st


def render_status_badge(status_text: str, badge_type: str = "info") -> None:
    """
    Render a styled glowing status badge.

    Args:
        status_text: Label text to display inside the badge.
        badge_type: Visual type ('running', 'completed', 'warning', 'error', 'info').
    """
    css_class = "badge-running"
    t_lower = badge_type.lower()

    if t_lower in {"completed", "success", "verified", "passed"}:
        css_class = "badge-completed"
    elif t_lower in {"warning", "caution", "pending"}:
        css_class = "badge-warning"
    elif t_lower in {"error", "failed", "critical"}:
        css_class = "badge-error"

    html = f'<span class="badge {css_class}">{status_text}</span>'
    st.markdown(html, unsafe_allow_html=True)
