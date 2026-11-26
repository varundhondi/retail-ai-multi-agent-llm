"""Streamlit application entry point for the Retail Business Analytics frontend."""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root directory is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import streamlit as st

from frontend.components.navbar import render_navbar
from frontend.components.sidebar import render_sidebar
from frontend.pages.agents import render_agents_page
from frontend.pages.analytics import render_analytics_page
from frontend.pages.dashboard import render_dashboard_page
from frontend.pages.export import render_export_page
from frontend.pages.home import render_home_page
from frontend.pages.reports import render_reports_page
from frontend.pages.settings import render_settings_page
from frontend.pages.upload import render_upload_page
from frontend.utils.session_state import init_session_state
from frontend.utils.theme import inject_custom_css


st.set_page_config(
    page_title="Retail AI Decision Intelligence Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Render the application shell and route to the selected page."""
    inject_custom_css()
    init_session_state()

    selected_page = render_sidebar()
    render_navbar()

    pages = {
        "Home": render_home_page,
        "Dataset Upload": render_upload_page,
        "Analytics": render_analytics_page,
        "Dashboard": render_dashboard_page,
        "AI Agents": render_agents_page,
        "Executive Report": render_reports_page,
        "Export": render_export_page,
        "Settings": render_settings_page,
    }

    target_renderer = pages.get(selected_page, render_home_page)
    target_renderer()


if __name__ == "__main__":
    main()
