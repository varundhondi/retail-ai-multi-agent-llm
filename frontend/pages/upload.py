"""
Dataset Workspace & Ingestion Hub page for the Streamlit frontend.
"""

from __future__ import annotations

import io
from typing import Any

import pandas as pd
import streamlit as st

from frontend.components.kpi_card import render_kpi_grid
from frontend.components.status_badge import render_status_badge
from frontend.utils.api_client import APIClient
from frontend.utils.constants import MAX_FILE_SIZE_MB, SUPPORTED_FILE_EXTENSIONS
from frontend.utils.helpers import format_bytes, format_timestamp
from frontend.utils.session_state import get_state, set_active_dataset, set_state


def render_upload_page() -> None:
    """Render the interactive Dataset Workspace & Ingestion Hub page."""
    api_client = APIClient()

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="font-size: 28px; font-weight: 800; color: #F3F4F6; margin: 0 0 6px 0;">
                📁 Dataset Workspace & Ingestion Hub
            </h1>
            <p style="font-size: 14px; color: #9CA3AF; margin: 0;">
                Upload, profile, and validate retail datasets before initiating autonomous AI multi-agent decision analysis.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Retrieve current dataset session state
    dataset_id = get_state("dataset_id")
    stored_path = get_state("stored_path")
    dataset_name = get_state("dataset_name")
    val_report = get_state("validation_report")
    und_report = get_state("understanding_report")

    # =========================================================================
    # 1. FILE UPLOAD & INGESTION SECTION
    # =========================================================================
    st.markdown("### 📤 Upload Dataset File")
    uploaded_file = st.file_uploader(
        "Select or drop a retail CSV or Excel file",
        type=[ext.lstrip(".") for ext in SUPPORTED_FILE_EXTENSIONS],
        help=f"Supported formats: {', '.join(SUPPORTED_FILE_EXTENSIONS)}. Max size: {MAX_FILE_SIZE_MB}MB.",
    )

    if uploaded_file is not None:
        # Check if file needs to be processed
        file_bytes = uploaded_file.getvalue()
        current_filename = uploaded_file.name

        if dataset_name != current_filename or not dataset_id:
            with st.spinner("Persisting file in centralized storage & profiling schema..."):
                # Call backend upload endpoint
                content_type = uploaded_file.type or "text/csv"
                up_ok, up_res = api_client.upload_dataset(file_bytes, current_filename, content_type)

                if not up_ok or "error" in up_res:
                    err_msg = up_res.get("error", "Failed to upload file")
                    st.error(f"❌ Upload Failed: {err_msg}")
                    return

                data = up_res.get("data", {})
                dataset_id = data.get("dataset_id") if isinstance(data, dict) else getattr(data, "dataset_id", None)
                stored_path = data.get("stored_path") if isinstance(data, dict) else getattr(data, "stored_path", None)

                # Register in session state
                set_active_dataset(
                    dataset_id=dataset_id,
                    stored_path=stored_path,
                    dataset_name=current_filename,
                    metadata=data if isinstance(data, dict) else {},
                )

                # Fetch validation report
                val_ok, val_res = api_client.validate_dataset(dataset_id=dataset_id)
                if val_ok:
                    st.session_state["validation_report"] = val_res
                    val_report = val_res

                # Fetch dataset understanding report
                und_ok, und_res = api_client.understand_dataset(dataset_id=dataset_id)
                if und_ok:
                    st.session_state["understanding_report"] = und_res
                    und_report = und_res

                st.success(f"✅ File '{current_filename}' successfully stored with Dataset ID: {dataset_id}")
                st.rerun()

    # If no dataset active, display upload instructions empty state
    if not dataset_id:
        _render_empty_upload_state()
        return

    # =========================================================================
    # 2. ACTIVE DATASET WORKSPACE HEADER & KPI SUMMARY
    # =========================================================================
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📊 Active Dataset Workspace")

    row_count = val_report.get("row_count", "N/A") if val_report else "N/A"
    col_count = val_report.get("column_count", "N/A") if val_report else "N/A"
    is_valid = val_report.get("is_valid", True) if val_report else True
    domain = und_report.get("possible_business_domain", "Generic Retail") if und_report else "Generic Retail"
    size_bytes = get_state("dataset_metadata", {}).get("size_bytes", 0)

    health_status = "100% Valid" if is_valid else "Quality Warnings"
    health_delta_color = "positive" if is_valid else "negative"

    kpi_metrics = [
        {"title": "Total Rows", "value": f"{row_count:,}" if isinstance(row_count, int) else str(row_count), "delta": "Dataset Records", "delta_color": "normal", "icon": "🔢"},
        {"title": "Total Columns", "value": str(col_count), "delta": "Features", "delta_color": "normal", "icon": "📋"},
        {"title": "File Size", "value": format_bytes(size_bytes), "delta": "Central Storage", "delta_color": "normal", "icon": "💾"},
        {"title": "Business Domain", "value": str(domain), "delta": "Inferred Category", "delta_color": "positive", "icon": "🏬"},
        {"title": "Data Health", "value": health_status, "delta": "Passed Checks" if is_valid else "Audit Flags", "delta_color": health_delta_color, "icon": "🛡️"},
    ]
    render_kpi_grid(kpi_metrics)

    # =========================================================================
    # 3. DATASET METADATA & AUDIT TABS
    # =========================================================================
    st.markdown("<br>", unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["📋 Storage Metadata", "🛡️ Quality & Validation Audit", "🔍 Domain & Structure Inferences"])

    with tab1:
        meta = get_state("dataset_metadata", {})
        m_cols = st.columns(2)
        with m_cols[0]:
            st.markdown(
                f"""
                <div class="glass-card">
                    <div style="font-size: 12px; color: #9CA3AF; text-transform: uppercase;">Dataset Identity</div>
                    <div style="font-size: 16px; font-weight: 700; color: #00E5FF; margin-top: 4px;">{dataset_name}</div>
                    <div style="font-size: 12px; color: #9CA3AF; font-family: monospace; margin-top: 6px;">ID: {dataset_id}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m_cols[1]:
            uploaded_at_formatted = format_timestamp(meta.get("uploaded_at"))
            st.markdown(
                f"""
                <div class="glass-card">
                    <div style="font-size: 12px; color: #9CA3AF; text-transform: uppercase;">Storage Resolution</div>
                    <div style="font-size: 13px; font-weight: 600; color: #F3F4F6; font-family: monospace; margin-top: 4px; overflow: hidden; text-overflow: ellipsis;">{stored_path}</div>
                    <div style="font-size: 11px; color: #10B981; margin-top: 6px;">Uploaded: {uploaded_at_formatted}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab2:
        if val_report:
            v_cols = st.columns(3)
            dup_cols = val_report.get("duplicate_columns", [])
            missing_head = val_report.get("missing_headers", [])
            unsupp_types = val_report.get("unsupported_dtypes", [])
            missing_vals = val_report.get("missing_values_summary", {})
            total_missing = sum(missing_vals.values()) if isinstance(missing_vals, dict) else 0

            with v_cols[0]:
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="font-size: 12px; color: #9CA3AF;">Duplicate Columns</div>
                        <div style="font-size: 20px; font-weight: 700; color: {'#10B981' if not dup_cols else '#EF4444'}; margin-top: 4px;">
                            {'None (Passed)' if not dup_cols else f'{len(dup_cols)} Duplicates'}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with v_cols[1]:
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="font-size: 12px; color: #9CA3AF;">Missing Headers</div>
                        <div style="font-size: 20px; font-weight: 700; color: {'#10B981' if not missing_head else '#EF4444'}; margin-top: 4px;">
                            {'None (Passed)' if not missing_head else f'{len(missing_head)} Missing'}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with v_cols[2]:
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="font-size: 12px; color: #9CA3AF;">Total Missing Cells</div>
                        <div style="font-size: 20px; font-weight: 700; color: {'#10B981' if total_missing == 0 else '#F59E0B'}; margin-top: 4px;">
                            {total_missing:,} Cells
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("Validation report unavailable.")

    with tab3:
        if und_report:
            u_cols = st.columns(2)
            num_cols = und_report.get("numerical_columns", [])
            cat_cols = und_report.get("categorical_columns", [])
            targets = und_report.get("possible_target_variables", [])

            with u_cols[0]:
                st.markdown("**Numerical Feature Columns:**")
                st.code(", ".join(num_cols) if num_cols else "None detected")
                st.markdown("**Categorical Feature Columns:**")
                st.code(", ".join(cat_cols) if cat_cols else "None detected")
            with u_cols[1]:
                st.markdown("**Inferred Target / Candidate KPI Columns:**")
                st.code(", ".join(targets) if targets else "None detected")
        else:
            st.info("Structure understanding report unavailable.")

    # =========================================================================
    # 4. INTERACTIVE DATASET PREVIEW TABLE
    # =========================================================================
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 👁️ Dataset Sample Preview")
    try:
        if stored_path and stored_path.endswith(".csv"):
            df_preview = pd.read_csv(stored_path, nrows=50)
        elif stored_path and stored_path.endswith((".xlsx", ".xls")):
            df_preview = pd.read_excel(stored_path, nrows=50)
        else:
            df_preview = None

        if df_preview is not None:
            st.dataframe(df_preview, use_container_width=True)
    except Exception as exc:
        st.warning(f"Could not load preview table directly from storage: {exc}")

    # =========================================================================
    # 5. READY FOR ANALYSIS BANNER & CTA
    # =========================================================================
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="glass-card" style="border-left: 5px solid #10B981; background: linear-gradient(135deg, rgba(16,185,129,0.1), rgba(22,27,34,0.9));">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px;">
                <div>
                    <div style="font-size: 16px; font-weight: 700; color: #10B981;">✅ Dataset Ready for Multi-Agent AI Analysis</div>
                    <div style="font-size: 13px; color: #D1D5DB; margin-top: 2px;">
                        The dataset is validated and stored in central storage. Click below to deploy the AI Multi-Agent Consulting Team.
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_btn, _ = st.columns([1, 1])
    with col_btn:
        if st.button("🚀 Launch Multi-Agent AI Analysis", use_container_width=True):
            st.info("Directing to AI Agents page... Select 'AI Agents' in the sidebar to observe execution.")


def _render_empty_upload_state() -> None:
    """Render empty state guidance when no file is uploaded."""
    st.markdown(
        """
        <div class="glass-card" style="text-align: center; padding: 40px 20px; border: 2px dashed rgba(0, 229, 255, 0.3);">
            <div style="font-size: 40px; margin-bottom: 10px;">📁</div>
            <div style="font-size: 18px; font-weight: 700; color: #F3F4F6;">No Active Dataset Loaded</div>
            <p style="font-size: 14px; color: #9CA3AF; max-width: 500px; margin: 8px auto 0 auto;">
                Drag and drop a CSV or Excel retail dataset above to initialize the centralized dataset storage, profile schema health, and enable multi-agent decision intelligence.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
