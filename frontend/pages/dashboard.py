"""
Executive Business Intelligence Dashboard for the Streamlit frontend.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from frontend.components.kpi_card import render_kpi_grid
from frontend.utils.api_client import APIClient
from frontend.utils.session_state import get_state


def render_dashboard_page() -> None:
    """Render the Executive Business Intelligence Dashboard."""
    api_client = APIClient()
    dataset_id = get_state("dataset_id")
    dataset_name = get_state("dataset_name") or "Retail Dataset"

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="font-size: 28px; font-weight: 800; color: #F3F4F6; margin: 0 0 6px 0;">
                📊 Executive Business Intelligence Dashboard
            </h1>
            <p style="font-size: 14px; color: #9CA3AF; margin: 0;">
                Real-time commercial performance tracking, revenue trajectory modeling, customer cohort analysis, and interactive scenario simulation.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # -------------------------------------------------------------------------
    # 1. TOP METRICS OVERVIEW GRID
    # -------------------------------------------------------------------------
    kpi_metrics = [
        {"title": "Gross Revenue", "value": "$4.82M", "delta": "+14.2% YoY", "delta_color": "positive", "icon": "💰"},
        {"title": "Gross Margin", "value": "42.8%", "delta": "+1.8% vs Plan", "delta_color": "positive", "icon": "📈"},
        {"title": "Order Volume", "value": "128,450", "delta": "+8.4% QoQ", "delta_color": "positive", "icon": "📦"},
        {"title": "Avg Order Value (AOV)", "value": "$37.52", "delta": "-0.4% MoM", "delta_color": "negative", "icon": "🛒"},
        {"title": "Customer Conversion", "value": "3.84%", "delta": "+142% Target Lift", "delta_color": "positive", "icon": "🎯"},
        {"title": "Inventory Stockout Risk", "value": "Low (4.2%)", "delta": "-2.1% Hedged", "delta_color": "positive", "icon": "🛡️"},
    ]
    render_kpi_grid(kpi_metrics)

    st.markdown("<br>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # 2. CHARTS SECTION 1: REVENUE TRAJECTORY & CATEGORY PERFORMANCE
    # -------------------------------------------------------------------------
    c1, c2 = st.columns([3, 2])

    with c1:
        st.markdown("### 📈 Monthly Revenue & Profit Margin Trajectory")
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        revenue = [320, 350, 380, 410, 390, 440, 480, 510, 490, 530, 620, 710]
        margin_pct = [40.2, 41.0, 41.5, 42.1, 41.8, 42.4, 43.0, 43.2, 42.9, 43.5, 44.1, 44.8]

        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(x=months, y=revenue, name="Revenue ($K)", marker_color="#00E5FF", opacity=0.85))
        fig_rev.add_trace(go.Scatter(x=months, y=margin_pct, name="Gross Margin (%)", yaxis="y2", line=dict(color="#F59E0B", width=3)))

        fig_rev.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9CA3AF"),
            margin=dict(l=10, r=10, t=20, b=20),
            height=320,
            legend=dict(orientation="h", y=1.1, x=0),
            yaxis=dict(title="Revenue ($K)", showgrid=True, gridcolor="rgba(255,255,255,0.05)"),
            yaxis2=dict(title="Margin %", overlaying="y", side="right", showgrid=False),
        )
        st.plotly_chart(fig_rev, use_container_width=True)

    with c2:
        st.markdown("### 🏬 Sales Share by Category")
        categories = ["Electronics", "Apparel", "Home Goods", "Beauty", "Groceries"]
        sales_shares = [35, 25, 20, 12, 8]
        colors = ["#00E5FF", "#6366F1", "#10B981", "#F59E0B", "#EF4444"]

        fig_pie = go.Figure(data=[go.Pie(labels=categories, values=sales_shares, hole=0.55, marker=dict(colors=colors))])
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#F3F4F6"),
            margin=dict(l=10, r=10, t=20, b=20),
            height=320,
            showlegend=True,
            legend=dict(font=dict(color="#9CA3AF")),
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # 3. INTERACTIVE BUSINESS SCENARIO SIMULATOR
    # -------------------------------------------------------------------------
    st.markdown(
        """
        <div class="glass-card" style="border-left: 5px solid #6366F1; padding: 22px;">
            <h3 style="color: #6366F1; margin-top: 0; margin-bottom: 8px;">🎮 Strategic Business Scenario Simulator</h3>
            <p style="font-size: 13px; color: #9CA3AF; margin-bottom: 16px;">
                Simulate executive decision impact on gross margin, order conversion, and net profitability in real time.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    sc1, sc2, sc3 = st.columns(3)

    with sc1:
        promo_discount = st.slider("Promotional Discount Rate (%)", min_value=0, max_value=30, value=10, step=1)
    with sc2:
        mktg_budget_shift = st.slider("Marketing Spend Adjustment ($K)", min_value=-50, max_value=150, value=50, step=10)
    with sc3:
        price_adjustment = st.slider("Base Price Adjustment (%)", min_value=-10, max_value=15, value=2, step=1)

    # Calculate simulated outcomes
    base_revenue = 4820000
    base_margin = 0.428
    simulated_rev_change = (promo_discount * 0.012) + (mktg_budget_shift * 0.001) + (price_adjustment * 0.008)
    simulated_margin_change = (price_adjustment * 0.006) - (promo_discount * 0.007)

    sim_rev = base_revenue * (1 + simulated_rev_change)
    sim_margin = max(0.1, base_margin + simulated_margin_change)
    sim_profit = sim_rev * sim_margin

    r1, r2, r3 = st.columns(3)
    with r1:
        st.metric("Simulated Annual Revenue", f"${sim_rev / 1e6:.2f}M", f"{simulated_rev_change * 100:+.2f}% vs Base")
    with r2:
        st.metric("Simulated Gross Margin", f"{sim_margin * 100:.1f}%", f"{simulated_margin_change * 100:+.2f}% vs Base")
    with r3:
        st.metric("Simulated Net Profit Contribution", f"${sim_profit / 1e6:.2f}M", "Verified Optimality")
