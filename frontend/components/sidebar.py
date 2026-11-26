"""
Modern Enterprise Sidebar component.
"""

from __future__ import annotations

import streamlit as st

from frontend.utils.constants import APP_NAME, NAVIGATION_PAGES
from frontend.utils.session_state import clear_dataset_state, get_state


def render_sidebar() -> str:
    """
    Render executive sidebar navigation controls and active status metrics.

    Returns:
        str: Currently selected page name.
    """
    st.sidebar.markdown(
        f"""
        <div style="padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 15px;">
            <div style="font-size: 18px; font-weight: 800; color: #00E5FF;">⚡ RETAIL AI</div>
            <div style="font-size: 11px; color: #9CA3AF; margin-top: 2px;">Decision Intelligence Framework</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page_icons = {
        "Home": "🏠",
        "Dataset Upload": "📁",
        "Analytics": "📈",
        "Dashboard": "📊",
        "AI Agents": "🤖",
        "Executive Report": "👑",
        "Export": "📥",
        "Settings": "⚙️",
    }

    formatted_pages = [f"{page_icons.get(p, '🔹')}  {p}" for p in NAVIGATION_PAGES]
    selected_formatted = st.sidebar.radio("Navigation", formatted_pages, index=0)

    # Extract raw page name
    selected_page = selected_formatted.split("  ")[-1]

    st.sidebar.markdown("---")

    # Sidebar Dataset Status Widget
    dataset_id = get_state("dataset_id")
    dataset_name = get_state("dataset_name")

    if dataset_id:
        st.sidebar.markdown(
            f"""
            <div style="background: rgba(22, 27, 34, 0.8); border: 1px solid rgba(0,229,255,0.3); padding: 12px; border-radius: 8px; font-size: 12px;">
                <div style="color: #00E5FF; font-weight: 600; margin-bottom: 4px;">Active Dataset</div>
                <div style="color: #F3F4F6; font-weight: 500; overflow: hidden; text-overflow: ellipsis;">{dataset_name or 'Uploaded File'}</div>
                <div style="color: #9CA3AF; font-size: 10px; margin-top: 2px; font-family: monospace;">ID: {dataset_id[:12]}...</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.sidebar.button("Reset Dataset Session", use_container_width=True):
            clear_dataset_state()
            st.rerun()
    else:
        st.sidebar.info("No active dataset. Upload a file to begin.")

    return selected_page
