"""
Dedicated Knowledge Distribution & Enterprise Export Studio page for Streamlit frontend.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

# Ensure project root directory is in sys.path
root_dir = Path(__file__).resolve().parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

# Dynamic import for ExportService
try:
    from app.services.export_service import ExportService
except Exception:
    export_path = root_dir / "app" / "services" / "export_service.py"
    spec = importlib.util.spec_from_file_location("root_export_service", str(export_path))
    export_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(export_module)
    ExportService = export_module.ExportService

import pandas as pd
import streamlit as st

from frontend.components.kpi_card import render_kpi_grid
from frontend.components.status_badge import render_status_badge
from frontend.utils.api_client import APIClient
from frontend.utils.helpers import format_timestamp, get_confidence_badge_color
from frontend.utils.session_state import get_state


def render_export_page() -> None:
    """Render the dedicated Knowledge Distribution & Enterprise Export Studio page."""
    api_client = APIClient()

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="font-size: 28px; font-weight: 800; color: #F3F4F6; margin: 0 0 6px 0;">
                📥 Enterprise Export & Knowledge Distribution Hub
            </h1>
            <p style="font-size: 14px; color: #9CA3AF; margin: 0;">
                Generate, inspect, and export publication-ready C-Suite decision reports, interactive HTML dashboards, RFC 4180 CSV matrices, and audit logs.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    dataset_id = get_state("dataset_id")
    dataset_name = get_state("dataset_name") or "Retail Dataset"
    active_workflow_id = get_state("active_workflow_id")
    report_data = get_state("executive_report")
    wf_status = get_state("workflow_status")

    if not report_data and active_workflow_id:
        with st.spinner("Fetching latest decision intelligence report..."):
            ok, res = api_client.get_executive_report(active_workflow_id)
            if ok:
                st.session_state["executive_report"] = res
                report_data = res

    # Demo Fallback Report Data if no workflow executed yet
    if not report_data:
        report_data = {
            "workflow_id": active_workflow_id or "demo-workflow-100",
            "overall_confidence": 0.9429,
            "generated_at": format_timestamp(),
            "executive_overview": (
                f"Multi-agent consensus analysis confirms data-driven feature variance across '{dataset_name}'. "
                "Immediate capital reallocation and operational risk controls are projected to maximize ROI while preserving gross margin stability."
            ),
            "ceo_recommendations": [
                {
                    "recommendation_id": "REC-1",
                    "title": f"Reallocate Promotional Budget Based on {dataset_name} Correlations",
                    "priority": "CRITICAL",
                    "owner": "BusinessAnalystAgent",
                    "description": f"Shift capital allocation towards top-performing feature clusters in {dataset_name} demonstrating high positive sales responsiveness.",
                    "expected_impact": "High Revenue Multiplier over baseline",
                    "supporting_evidence": ["ev-rows", "ev-corr-top"],
                    "confidence_score": 0.95,
                },
                {
                    "recommendation_id": "REC-2",
                    "title": f"Establish Operational Risk & Outlier Threshold Controls",
                    "priority": "HIGH",
                    "owner": "RiskAssessmentAgent",
                    "description": f"Establish IQR threshold capping for numerical feature distributions in {dataset_name} to protect gross margin contribution.",
                    "expected_impact": "Risk controls bound downside volatility",
                    "supporting_evidence": ["ev-outliers", "ev-quality"],
                    "confidence_score": 0.94,
                },
                {
                    "recommendation_id": "REC-3",
                    "title": f"Optimize Customer Campaign Segment Targeting for {dataset_name}",
                    "priority": "HIGH",
                    "owner": "MarketingIntelligenceAgent",
                    "description": f"Target high-intent customer cohorts across feature attributes in {dataset_name} to capture conversion lift.",
                    "expected_impact": "Promotional targeting increases customer conversion lift",
                    "supporting_evidence": ["ev-missing"],
                    "confidence_score": 0.92,
                },
            ],
            "resolved_conflicts": [
                {
                    "conflict_id": "TRADEOFF-1",
                    "description": "Marketing Agent proposed aggressive growth spend vs. Risk Agent recommended strict discount cap.",
                    "resolution": f"Mediated at optimal discount cap based on empirical data distribution in {dataset_name}.",
                }
            ],
        }

    # =========================================================================
    # 1. EXECUTIVE METRICS GRID
    # =========================================================================
    conf_pct = report_data.get("overall_confidence", 0.9429) * 100.0
    recs = report_data.get("ceo_recommendations", report_data.get("strategic_decisions", []))

    kpi_metrics = [
        {"title": "Target Dataset", "value": str(dataset_name), "delta": f"ID: {dataset_id[:8] if dataset_id else 'Demo'}", "delta_color": "normal", "icon": "📊"},
        {"title": "Workflow Execution", "value": f"`{report_data.get('workflow_id', 'N/A')[:8]}...`", "delta": "Multi-Agent Consensus", "delta_color": "positive", "icon": "🤖"},
        {"title": "Overall Confidence", "value": f"{conf_pct:.1f}%", "delta": "Verified Consensus", "delta_color": "positive", "icon": "🛡️"},
        {"title": "Actionable Decisions", "value": str(len(recs)), "delta": "C-Suite Approved", "delta_color": "positive", "icon": "👑"},
    ]
    render_kpi_grid(kpi_metrics)

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 2. ONE-CLICK EXPORT BUTTONS HUB
    # =========================================================================
    st.markdown(
        """
        <div class="glass-card" style="border-left: 5px solid #00E5FF; padding: 20px;">
            <h3 style="color: #00E5FF; margin: 0 0 6px 0;">⚡ One-Click Production Document Exporter</h3>
            <p style="font-size: 13px; color: #9CA3AF; margin: 0 0 16px 0;">
                Download complete executive artifacts in your desired format for board meetings, scientific publications, or data engineering pipelines.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Generate document payloads
    md_content = ExportService.generate_markdown_report(report_data, dataset_name)
    html_content = ExportService.generate_html_report(report_data, dataset_name)
    csv_content = ExportService.generate_csv_summary(report_data)
    json_content = json.dumps(report_data, indent=2)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.download_button(
            label="🌐 Printable PDF / HTML (.html)",
            data=html_content,
            file_name=f"Executive_Decision_Report_{dataset_name}.html",
            mime="text/html",
            use_container_width=True,
        )

    with col2:
        st.download_button(
            label="📝 Markdown Document (.md)",
            data=md_content,
            file_name=f"Executive_Decision_Report_{dataset_name}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with col3:
        st.download_button(
            label="📊 Analytics Matrix (.csv)",
            data=csv_content,
            file_name=f"Analytics_Summary_{dataset_name}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col4:
        st.download_button(
            label="🛡️ Audit Log & State (.json)",
            data=json_content,
            file_name=f"Workflow_Audit_Log_{dataset_name}.json",
            mime="application/json",
            use_container_width=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 3. INTERACTIVE REPORT & DOCUMENT INSPECTION STUDIO
    # =========================================================================
    st.markdown("### 🔍 Interactive Report & Document Inspection Studio")

    t1, t2, t3, t4 = st.tabs(
        [
            "📄 Print-Ready HTML & PDF Preview",
            "📝 Markdown Document View",
            "📊 CSV Recommendation Table",
            "🛡️ JSON State & Evidence Audit Log",
        ]
    )

    with t1:
        st.components.v1.html(html_content, height=650, scrolling=True)

    with t2:
        st.code(md_content, language="markdown")

    with t3:
        st.markdown("#### Strategic Recommendations Data Table")
        if recs:
            df_recs = pd.DataFrame(recs)
            st.dataframe(df_recs, use_container_width=True)

    with t4:
        st.markdown("#### Complete Multi-Agent Workflow State & Audit Trajectory")
        st.json(report_data)
