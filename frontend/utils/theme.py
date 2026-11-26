"""
Enterprise dark theme and custom CSS styling for the Streamlit frontend.
"""

from __future__ import annotations

import streamlit as st

# Color Palette Design Tokens
COLOR_PRIMARY = "#00E5FF"       # Cyan Glow
COLOR_SECONDARY = "#6366F1"     # Indigo CEO
COLOR_BG_PRIMARY = "#0E1117"    # Dark Slate Canvas
COLOR_BG_SECONDARY = "#161B22"  # Card Surface
COLOR_BG_HOVER = "#21262D"      # Hover Surface
COLOR_TEXT_PRIMARY = "#F3F4F6"  # Light Text
COLOR_TEXT_MUTED = "#9CA3AF"    # Muted Gray
COLOR_SUCCESS = "#10B981"       # Emerald
COLOR_WARNING = "#F59E0B"       # Amber
COLOR_ERROR = "#EF4444"         # Rose


def inject_custom_css() -> None:
    """Inject modern dark enterprise styling into the Streamlit application."""
    css = f"""
    <style>
    /* --------------------------------------------------------------------- */
    /* 1. Global Canvas & Typography Overrides                               */
    /* --------------------------------------------------------------------- */
    .stApp {{
        background-color: {COLOR_BG_PRIMARY};
        color: {COLOR_TEXT_PRIMARY};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        line-height: 1.5;
    }}

    /* Hide Default Streamlit Sidebar Page Navigation */
    [data-testid="stSidebarNav"],
    div[data-testid="stSidebarNav"],
    [data-testid="stSidebarNavItems"],
    ul[data-testid="stSidebarNavItems"] {{
        display: none !important;
    }}

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {{
        background-color: {COLOR_BG_SECONDARY};
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }}

    /* Typography Hierarchy */
    h1, h2, h3, h4, h5, h6 {{
        color: {COLOR_TEXT_PRIMARY} !important;
        font-weight: 700;
        letter-spacing: -0.025em;
        margin-top: 0;
    }}

    /* --------------------------------------------------------------------- */
    /* 2. Glassmorphic Card Containers                                       */
    /* --------------------------------------------------------------------- */
    .glass-card {{
        background: rgba(22, 27, 34, 0.85);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.25s ease, box-shadow 0.25s ease;
    }}

    .glass-card:hover {{
        border-color: rgba(0, 229, 255, 0.35);
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0, 229, 255, 0.08);
    }}

    /* --------------------------------------------------------------------- */
    /* 3. Executive KPI Metric Cards                                         */
    /* --------------------------------------------------------------------- */
    .kpi-card {{
        background: {COLOR_BG_SECONDARY};
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 18px 20px;
        text-align: left;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        transition: border-color 0.2s ease, transform 0.2s ease;
    }}

    .kpi-card:hover {{
        border-color: rgba(0, 229, 255, 0.4);
        transform: translateY(-2px);
    }}

    .kpi-title {{
        color: {COLOR_TEXT_MUTED};
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 6px;
    }}

    .kpi-value {{
        color: {COLOR_TEXT_PRIMARY};
        font-size: 26px;
        font-weight: 800;
        letter-spacing: -0.03em;
        line-height: 1.1;
    }}

    .kpi-delta {{
        font-size: 12px;
        font-weight: 600;
        margin-top: 6px;
    }}

    .kpi-delta-positive {{ color: {COLOR_SUCCESS}; }}
    .kpi-delta-negative {{ color: {COLOR_ERROR}; }}
    .kpi-delta-neutral  {{ color: {COLOR_TEXT_MUTED}; }}

    /* --------------------------------------------------------------------- */
    /* 4. Glowing Status Badges                                              */
    /* --------------------------------------------------------------------- */
    .badge {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }}

    .badge-running {{
        background: rgba(0, 229, 255, 0.12);
        color: {COLOR_PRIMARY};
        border: 1px solid {COLOR_PRIMARY};
        box-shadow: 0 0 10px rgba(0, 229, 255, 0.2);
    }}

    .badge-completed {{
        background: rgba(16, 185, 129, 0.12);
        color: {COLOR_SUCCESS};
        border: 1px solid {COLOR_SUCCESS};
        box-shadow: 0 0 10px rgba(16, 185, 129, 0.2);
    }}

    .badge-warning {{
        background: rgba(245, 158, 11, 0.12);
        color: {COLOR_WARNING};
        border: 1px solid {COLOR_WARNING};
    }}

    .badge-error {{
        background: rgba(239, 68, 68, 0.12);
        color: {COLOR_ERROR};
        border: 1px solid {COLOR_ERROR};
    }}

    /* --------------------------------------------------------------------- */
    /* 5. Custom Streamlit Control Buttons & Tabs                            */
    /* --------------------------------------------------------------------- */
    .stButton > button {{
        background: linear-gradient(135deg, {COLOR_PRIMARY}, {COLOR_SECONDARY}) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        padding: 10px 22px !important;
        transition: transform 0.2s ease, opacity 0.2s ease, box-shadow 0.2s ease !important;
        box-shadow: 0 4px 15px rgba(0, 229, 255, 0.2) !important;
    }}

    .stButton > button:hover {{
        opacity: 0.95 !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(0, 229, 255, 0.35) !important;
    }}

    /* Streamlit Tab Headers Styling */
    button[data-baseweb="tab"] {{
        background-color: transparent !important;
        color: {COLOR_TEXT_MUTED} !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        border-radius: 6px !important;
        padding: 8px 16px !important;
        border: 1px solid transparent !important;
    }}

    button[data-baseweb="tab"][aria-selected="true"] {{
        background-color: rgba(0, 229, 255, 0.1) !important;
        color: {COLOR_PRIMARY} !important;
        border: 1px solid {COLOR_PRIMARY} !important;
    }}

    /* Dataframe Overrides */
    div[data-testid="stDataFrame"] {{
        background: rgba(22, 27, 34, 0.8) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
    }}

    /* --------------------------------------------------------------------- */
    /* 6. Animations & Custom Scrollbars                                     */
    /* --------------------------------------------------------------------- */
    @keyframes pulse-dot {{
        0% {{ transform: scale(0.95); opacity: 0.8; }}
        50% {{ transform: scale(1.15); opacity: 1; }}
        100% {{ transform: scale(0.95); opacity: 0.8; }}
    }}

    ::-webkit-scrollbar {{
        width: 6px;
        height: 6px;
    }}
    ::-webkit-scrollbar-track {{
        background: {COLOR_BG_PRIMARY};
    }}
    ::-webkit-scrollbar-thumb {{
        background: #2D3748;
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: {COLOR_PRIMARY};
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
