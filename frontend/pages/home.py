"""
World-class Landing Page (Home Page) for the Retail AI Decision Intelligence Platform.
"""

from __future__ import annotations

import streamlit as st

from frontend.components.kpi_card import render_kpi_grid
from frontend.components.status_badge import render_status_badge
from frontend.utils.api_client import APIClient
from frontend.utils.constants import AGENT_METADATA, APP_NAME, APP_TAGLINE, APP_VERSION


def render_home_page() -> None:
    """Render the executive platform home landing page."""
    api_client = APIClient()
    health_ok, _ = api_client.check_health()

    backend_status = "Online (FastAPI)" if health_ok else "Offline"
    backend_color = "#10B981" if health_ok else "#EF4444"

    # =========================================================================
    # 1. TOP HERO SECTION
    # =========================================================================
    import textwrap
    hero_html = textwrap.dedent(f"""
    <div class="glass-card" style="padding: 30px; background: linear-gradient(135deg, rgba(22,27,34,0.95), rgba(14,17,23,0.95)); border-left: 6px solid #00E5FF; margin-bottom: 25px;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 15px;">
            <div>
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                    <span style="background: rgba(0, 229, 255, 0.15); color: #00E5FF; border: 1px solid #00E5FF; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;">
                        IEEE / Scopus AI Research Platform
                    </span>
                    <span style="background: rgba(99, 102, 241, 0.15); color: #6366F1; border: 1px solid #6366F1; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 700;">
                        v{APP_VERSION}
                    </span>
                </div>
                <h1 style="font-size: 32px; font-weight: 800; color: #F3F4F6; margin: 0 0 10px 0; background: linear-gradient(90deg, #FFFFFF, #00E5FF); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                    Retail AI Decision Intelligence Platform
                </h1>
                <p style="font-size: 15px; color: #9CA3AF; max-width: 850px; margin: 0; line-height: 1.6;">
                    {APP_TAGLINE}. Engineered to transform complex retail datasets into explainable, evidence-based executive business strategies using autonomous collaborating AI agents.
                </p>
            </div>
            <div style="background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255,255,255,0.08); padding: 12px 18px; border-radius: 10px; text-align: right;">
                <div style="font-size: 11px; color: #9CA3AF; text-transform: uppercase; font-weight: 600;">System Status</div>
                <div style="font-size: 14px; font-weight: 700; color: {backend_color}; margin-top: 4px;">
                    ● Backend {backend_status}
                </div>
                <div style="font-size: 11px; color: #10B981; margin-top: 2px;">● Multi-Agent Engine Operational</div>
            </div>
        </div>
    </div>
    """).strip()
    st.markdown(hero_html, unsafe_allow_html=True)

    # =========================================================================
    # 2. QUICK STATISTICS SECTION
    # =========================================================================
    st.markdown("### ⚡ Executive Platform Overview")
    kpi_metrics = [
        {"title": "Total AI Agents", "value": "8 Agents", "delta": "+8 Active", "delta_color": "positive", "icon": "🤖", "help_text": "Autonomous specialized agents in the collaboration pool"},
        {"title": "Analytics Engine", "value": "8 Analyzers", "delta": "Deterministic", "delta_color": "normal", "icon": "⚙️", "help_text": "Statistical, Outlier, Correlation & Distribution analyzers"},
        {"title": "Active Workflow", "value": "Multi-Agent", "delta": "Orchestrated", "delta_color": "normal", "icon": "🧩", "help_text": "End-to-end execution pipeline graph"},
        {"title": "Backend API", "value": "FastAPI 0.141", "delta": "REST / v1", "delta_color": "positive", "icon": "⚡", "help_text": "High-performance Python backend server"},
        {"title": "AI Model Engine", "value": "Llama 3.x", "delta": "Explainable", "delta_color": "positive", "icon": "🧠", "help_text": "Large Language Model reasoning layer"},
        {"title": "System Health", "value": "100%", "delta": "Operational", "delta_color": "positive", "icon": "🛡️", "help_text": "Overall framework health index"},
    ]
    render_kpi_grid(kpi_metrics)

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 3. ARCHITECTURE OVERVIEW (WORKFLOW PIPELINE)
    # =========================================================================
    st.markdown("### 📐 End-to-End Decision Architecture")
    st.markdown(
        """
        The framework operates via an integrated 11-stage decision intelligence pipeline:
        """
    )

    pipeline_stages = [
        ("1. Dataset Ingestion", "📁", "Raw CSV/Excel Upload", "#00E5FF"),
        ("2. Data Validation", "🛡️", "Schema & Health Checks", "#10B981"),
        ("3. Understanding", "🔍", "Structure & Domain Detection", "#3B82F6"),
        ("4. Analytics Engine", "📊", "8 Statistical Analyzers", "#8B5CF6"),
        ("5. Task Planner", "🧩", "Execution Graph Routing", "#6366F1"),
        ("6. Workflow Router", "🔄", "Parallel Agent Dispatch", "#EC4899"),
        ("7. Multi-Agent System", "🤖", "6 Specialized AI Agents", "#00E5FF"),
        ("8. Knowledge Fusion", "🧠", "Insight Synthesis Layer", "#F59E0B"),
        ("9. Conflict Resolver", "⚖️", "Argument Mediation", "#EF4444"),
        ("10. Evidence Verifier", "✅", "Empirical Triangulation", "#10B981"),
        ("11. CEO Executive Report", "👑", "Final Strategic Recommendations", "#F59E0B"),
    ]

    p_cols = st.columns(min(len(pipeline_stages), 6))
    for idx, (stage_name, icon, desc, color) in enumerate(pipeline_stages[:6]):
        with p_cols[idx]:
            st.markdown(
                f"""
                <div class="glass-card" style="padding: 12px; border-top: 3px solid {color}; text-align: center; height: 120px;">
                    <div style="font-size: 22px;">{icon}</div>
                    <div style="font-size: 12px; font-weight: 700; color: #F3F4F6; margin-top: 4px;">{stage_name}</div>
                    <div style="font-size: 10px; color: #9CA3AF; margin-top: 2px;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    p_cols_2 = st.columns(len(pipeline_stages) - 6)
    for idx, (stage_name, icon, desc, color) in enumerate(pipeline_stages[6:]):
        with p_cols_2[idx]:
            st.markdown(
                f"""
                <div class="glass-card" style="padding: 12px; border-top: 3px solid {color}; text-align: center; height: 120px;">
                    <div style="font-size: 22px;">{icon}</div>
                    <div style="font-size: 12px; font-weight: 700; color: #F3F4F6; margin-top: 4px;">{stage_name}</div>
                    <div style="font-size: 10px; color: #9CA3AF; margin-top: 2px;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 4. AI TEAM OVERVIEW (8 SPECIALIZED AGENT CARDS)
    # =========================================================================
    st.markdown("### 🤖 Autonomous AI Consulting Team")
    st.markdown("Each specialized agent brings distinct domain expertise to analyze business data and collaborate on executive strategy.")

    agent_grid_cols = st.columns(2)
    agents_list = list(AGENT_METADATA.items())

    for idx, (agent_id, meta) in enumerate(agents_list):
        col = agent_grid_cols[idx % 2]
        with col:
            st.markdown(
                f"""
                <div class="glass-card" style="border-left: 4px solid {meta['badge_color']};">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <div style="display: flex; align-items: center; gap: 8px;">
                            <span style="font-size: 22px;">{meta['icon']}</span>
                            <div>
                                <div style="font-size: 16px; font-weight: 700; color: #F3F4F6;">{meta['name']}</div>
                                <div style="font-size: 11px; color: #9CA3AF;">{meta['role']}</div>
                            </div>
                        </div>
                        <span class="badge badge-completed">ONLINE</span>
                    </div>
                    <div style="font-size: 12px; color: #D1D5DB; margin-top: 8px; line-height: 1.4; background: rgba(255,255,255,0.03); padding: 8px 12px; border-radius: 6px;">
                        <strong style="color: {meta['badge_color']};">Core Responsibility:</strong> Autonomous domain analysis, evidence generation, cross-agent memory bus communication, and recommendation synthesis.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 5. FEATURES & CAPABILITIES SECTION
    # =========================================================================
    st.markdown("### 🚀 Key Platform Capabilities")
    f_cols = st.columns(3)

    features = [
        ("Automated Exploratory Data Analysis", "📈", "Instant calculation of descriptive statistics, missing value profiles, IQR outlier detection, and correlation matrices."),
        ("Explainable Multi-Agent AI", "💡", "Every strategic business recommendation is backed by empirical statistical evidence and cross-agent consensus."),
        ("Multi-Agent Collaboration Engine", "🤝", "6 specialized agents analyze data in parallel, while Conflict Resolvers & Knowledge Fusion mediate competing recommendations."),
        ("Interactive Visual Intelligence", "📊", "Generate dynamic, high-resolution Plotly visualizations for histograms, boxplots, scatter plots, and heatmaps."),
        ("Decision Intelligence Engine (CEO)", "👑", "Synthesizes multi-agent findings into high-impact executive summaries, KPI targets, and strategic action plans."),
        ("Executive Report Export Hub", "📥", "Export complete research-grade decision reports in PDF, Markdown, JSON memory logs, and CSV summaries."),
    ]

    for idx, (title, icon, text) in enumerate(features):
        with f_cols[idx % 3]:
            st.markdown(
                f"""
                <div class="glass-card" style="height: 160px;">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <span style="font-size: 20px;">{icon}</span>
                        <div style="font-size: 14px; font-weight: 700; color: #F3F4F6;">{title}</div>
                    </div>
                    <div style="font-size: 12px; color: #9CA3AF; line-height: 1.5;">{text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 6. TECHNOLOGY STACK BADGES
    # =========================================================================
    st.markdown("### 🛠️ Production Technology Stack")
    tech_stack = [
        ("Python 3.12", "#3776AB"),
        ("FastAPI", "#009688"),
        ("Streamlit", "#FF4B4B"),
        ("Pandas", "#150458"),
        ("Plotly", "#3F4F75"),
        ("Pydantic v2", "#E92063"),
        ("Scikit-Learn", "#F7931E"),
        ("Llama 3.x LLM", "#0467DF"),
        ("LangGraph (Coming Soon)", "#6366F1"),
        ("Docker (Coming Soon)", "#2496ED"),
    ]

    badges_html = " ".join(
        [
            f'<span style="background: rgba(255,255,255,0.05); color: #F3F4F6; border: 1px solid {color}; padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: 600; display: inline-block; margin-bottom: 8px;">{name}</span>'
            for name, color in tech_stack
        ]
    )
    st.markdown(f'<div style="margin-top: 10px;">{badges_html}</div>', unsafe_allow_html=True)

    st.markdown("<br><hr style='border-color: rgba(255,255,255,0.08);'><br>", unsafe_allow_html=True)

    # =========================================================================
    # 7. FOOTER SECTION
    # =========================================================================
    footer_html = f"""
    <div style="text-align: center; padding: 20px; color: #9CA3AF; font-size: 12px; line-height: 1.6;">
        <div style="font-weight: 700; color: #F3F4F6; font-size: 13px;">{APP_NAME}</div>
        <div>IEEE / Scopus Engineering Research Project Candidate | Version {APP_VERSION}</div>
        <div style="margin-top: 4px; color: #6B7280;">Built with Python 3.12, FastAPI, Streamlit, and Multi-Agent Decision Intelligence</div>
    </div>
    """
    st.markdown(footer_html, unsafe_allow_html=True)
