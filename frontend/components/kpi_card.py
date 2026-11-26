"""
Reusable KPI Metric Card component.
"""

from __future__ import annotations

from typing import Any
import streamlit as st


def render_kpi_card(
    title: str,
    value: str | int | float,
    delta: str | None = None,
    delta_color: str = "normal",
    icon: str | None = None,
    help_text: str | None = None,
) -> None:
    """
    Render a styled executive KPI metric card.

    Args:
        title: Card header metric title.
        value: Main metric display value.
        delta: Optional delta metric change string (+12.4%, -3.1%).
        delta_color: Delta color indicator ('positive', 'negative', 'neutral', 'normal').
        icon: Optional visual emoji/icon prefix.
        help_text: Optional tooltip help message.
    """
    delta_html = ""
    if delta:
        css_class = "kpi-delta-neutral"
        if delta_color == "positive" or (delta_color == "normal" and delta.startswith("+")):
            css_class = "kpi-delta-positive"
        elif delta_color == "negative" or (delta_color == "normal" and delta.startswith("-")):
            css_class = "kpi-delta-negative"
        delta_html = f'<div class="kpi-delta {css_class}">{delta}</div>'

    icon_html = f"{icon} " if icon else ""
    help_attr = f'title="{help_text}"' if help_text else ""

    html = (
        f'<div class="kpi-card" {help_attr}>'
        f'<div class="kpi-title">{icon_html}{title}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'{delta_html}'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_kpi_grid(metrics: list[dict[str, Any]]) -> None:
    """Render a multi-column grid of KPI metric cards."""
    if not metrics:
        return
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            render_kpi_card(
                title=m.get("title", "Metric"),
                value=m.get("value", "N/A"),
                delta=m.get("delta"),
                delta_color=m.get("delta_color", "normal"),
                icon=m.get("icon"),
                help_text=m.get("help_text"),
            )
