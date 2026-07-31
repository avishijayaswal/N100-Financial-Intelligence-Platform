"""
N100 Financial Intelligence Platform
Sprint 4 - Day 23

Home Dashboard
"""

import streamlit as st
import plotly.express as px
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from src.dashboard.utils.db import (
    get_home_kpis,
    get_sector_breakdown,
    get_top_quality_companies,
)

# =============================================================================
# Sidebar
# =============================================================================

st.sidebar.header("Dashboard Filters")

selected_year = st.sidebar.selectbox(
    "Select Financial Year",
    options=[2024, 2023, 2022, 2021, 2020, 2019],
    index=0,
)

# =============================================================================
# Load Data
# =============================================================================

kpis = get_home_kpis(selected_year)

sector_df = get_sector_breakdown(selected_year)

top_companies = get_top_quality_companies(selected_year)

# =============================================================================
# Page Title
# =============================================================================

st.title("🏠 Home Dashboard")

st.caption(f"Financial Snapshot • {selected_year}")

st.divider()

# =============================================================================
# KPI Cards
# =============================================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Average ROE",
        f"{kpis['average_roe']:.2f}%"
    )

with col2:
    st.metric(
        "Median P/E",
        f"{kpis['median_pe']:.2f}"
    )

with col3:
    st.metric(
        "Median Debt / Equity",
        f"{kpis['median_de']:.2f}"
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Total Companies",
        kpis["companies"]
    )

with col5:
    st.metric(
        "Median Revenue CAGR (5Y)",
        f"{kpis['median_revenue_cagr']:.2f}%"
    )

with col6:
    st.metric(
        "Debt-Free Companies",
        kpis["debt_free"]
    )

st.divider()

# =============================================================================
# Charts
# =============================================================================

left, right = st.columns([1.1, 0.9])

# -----------------------------------------------------------------------------
# Sector Breakdown
# -----------------------------------------------------------------------------

with left:

    st.subheader("Sector Distribution")

    if sector_df.empty:

        st.info("No sector data available.")

    else:

        fig = px.pie(
            sector_df,
            names="broad_sector",
            values="companies",
            hole=0.55,
        )

        fig.update_layout(
            margin=dict(
                l=20,
                r=20,
                t=40,
                b=20,
            ),
            legend_title="Sector",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

# -----------------------------------------------------------------------------
# Top Companies
# -----------------------------------------------------------------------------

with right:

    st.subheader("Top 5 Quality Companies")

    if top_companies.empty:

        st.info("No data available.")

    else:

        display_df = top_companies.copy()

        display_df.columns = [
            "Company",
            "Sector",
            "ROE %",
            "Revenue CAGR 5Y %",
            "Quality Score",
        ]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
        )

st.divider()

# =============================================================================
# Footer
# =============================================================================

st.success(
    "Dashboard metrics update automatically when the financial year changes."
)