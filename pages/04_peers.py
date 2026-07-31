"""
N100 Financial Intelligence Platform
Sprint 4 - Day 24

Peer Comparison Dashboard

Features
--------
- Peer Group Selection
- Company Selection
- Benchmark Company Display
- Radar Chart Comparison
- KPI Comparison Table
- Peer Percentile Rankings

Reuses Sprint 3 Peer Engine.
"""

from pathlib import Path
import sys

# =============================================================================
# Project Imports
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

# =============================================================================
# Imports
# =============================================================================

import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go

from src.dashboard.utils.db import (
    get_latest_snapshot,
    get_peer_groups,
    get_peers,
    get_peer_percentiles,
)

# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="Peer Comparison",
    layout="wide",
)

st.title("👥 Peer Comparison Dashboard")

st.markdown(
    """
Compare a company against its peer group using
financial KPIs, percentile rankings and radar charts.
"""
)

# =============================================================================
# Load Dashboard Snapshot
# =============================================================================

snapshot = get_latest_snapshot()

if snapshot.empty:

    st.error("No financial data available.")

    st.stop()

# =============================================================================
# Load Peer Groups
# =============================================================================

peer_group_df = get_peer_groups()

if peer_group_df.empty:

    st.warning("No peer groups found.")

    st.stop()

peer_group_names = sorted(
    peer_group_df["peer_group_name"].dropna().unique()
)

# =============================================================================
# Sidebar
# =============================================================================

st.sidebar.header("Peer Selection")

selected_group = st.sidebar.selectbox(
    "Peer Group",
    peer_group_names,
)

# =============================================================================
# Companies in Selected Group
# =============================================================================

peer_companies = get_peers(selected_group)

if peer_companies.empty:

    st.warning("No companies found for this peer group.")

    st.stop()

company_lookup = dict(
    zip(
        peer_companies["company_name"],
        peer_companies["company_id"],
    )
)

selected_company_name = st.sidebar.selectbox(
    "Company",
    sorted(company_lookup.keys()),
)

selected_company = company_lookup[selected_company_name]

# =============================================================================
# Benchmark Company
# =============================================================================

benchmark_df = peer_companies[
    peer_companies["is_benchmark"] == 1
]

benchmark_name = "Not Available"

benchmark_id = None

if not benchmark_df.empty:

    benchmark_name = benchmark_df.iloc[0]["company_name"]

    benchmark_id = benchmark_df.iloc[0]["company_id"]

# =============================================================================
# Page Header
# =============================================================================

left, right = st.columns(2)

with left:

    st.metric(
        "Selected Company",
        selected_company_name,
    )

with right:

    st.metric(
        "Benchmark Company",
        benchmark_name,
    )

# =============================================================================
# Financial Snapshot
# =============================================================================

peer_snapshot = snapshot[
    snapshot["company_id"].isin(
        peer_companies["company_id"]
    )
].copy()

selected_row = peer_snapshot[
    peer_snapshot["company_id"] == selected_company
]

benchmark_row = peer_snapshot[
    peer_snapshot["company_id"] == benchmark_id
]

if selected_row.empty:

    st.error("Selected company data unavailable.")

    st.stop()

selected_row = selected_row.iloc[0]

if not benchmark_row.empty:

    benchmark_row = benchmark_row.iloc[0]

# =============================================================================
# Radar Metrics
# =============================================================================

RADAR_METRICS = {

    "ROE":
        "return_on_equity_pct",

    "ROCE":
        "roce_percentage",

    "Net Profit Margin":
        "net_profit_margin_pct",

    "Operating Margin":
        "operating_profit_margin_pct",

    "Debt / Equity":
        "debt_to_equity",

    "Interest Coverage":
        "interest_coverage",

    "Asset Turnover":
        "asset_turnover",

    "Free Cash Flow":
        "free_cash_flow_cr",
}

# =============================================================================
# Helper Function
# =============================================================================

def get_metric_values(row):

    values = []

    for column in RADAR_METRICS.values():

        value = row.get(column, np.nan)

        if pd.isna(value):

            value = 0

        values.append(value)

    return values

# =============================================================================
# Radar Chart Data
# =============================================================================

peer_average = (
    peer_snapshot[
        list(RADAR_METRICS.values())
    ]
    .mean(numeric_only=True)
)

selected_values = get_metric_values(selected_row)

average_values = []

for column in RADAR_METRICS.values():

    value = peer_average.get(column, np.nan)

    if pd.isna(value):

        value = 0

    average_values.append(value)

benchmark_values = None

if benchmark_id is not None and not benchmark_row.empty:

    benchmark_values = get_metric_values(benchmark_row)

labels = list(RADAR_METRICS.keys())

# Close polygon

selected_values += [selected_values[0]]
average_values += [average_values[0]]
labels_closed = labels + [labels[0]]

if benchmark_values is not None:

    benchmark_values += [benchmark_values[0]]

# =============================================================================
# Radar Chart
# =============================================================================

fig = go.Figure()

# ---------------------------------------------------------
# Selected Company
# ---------------------------------------------------------

fig.add_trace(

    go.Scatterpolar(

        r=selected_values,

        theta=labels_closed,

        fill="toself",

        name=selected_company_name,

        line=dict(width=3),

    )
)

# ---------------------------------------------------------
# Peer Average
# ---------------------------------------------------------

fig.add_trace(

    go.Scatterpolar(

        r=average_values,

        theta=labels_closed,

        fill="toself",

        name="Peer Average",

        line=dict(width=2),

    )
)

# ---------------------------------------------------------
# Benchmark Company
# ---------------------------------------------------------

if benchmark_values is not None:

    fig.add_trace(

        go.Scatterpolar(

            r=benchmark_values,

            theta=labels_closed,

            fill="toself",

            name=benchmark_name,

            line=dict(width=2),

        )
    )

fig.update_layout(

    polar=dict(

        radialaxis=dict(

            visible=True,

        )

    ),

    showlegend=True,

    height=650,

    margin=dict(

        l=30,

        r=30,

        t=40,

        b=30,

    ),

)

st.subheader("Radar Comparison")

st.plotly_chart(
    fig,
    use_container_width=True,
)

# =============================================================================
# KPI Summary Cards
# =============================================================================

st.markdown("---")

st.subheader("Selected Company Snapshot")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(

        "ROE",

        f"{selected_row['return_on_equity_pct']:.2f}%"

        if pd.notna(selected_row["return_on_equity_pct"])

        else "N/A"

    )

with col2:

    st.metric(

        "ROCE",

        f"{selected_row['roce_percentage']:.2f}%"

        if pd.notna(selected_row["roce_percentage"])

        else "N/A"

    )

with col3:

    st.metric(

        "Net Profit Margin",

        f"{selected_row['net_profit_margin_pct']:.2f}%"

        if pd.notna(selected_row["net_profit_margin_pct"])

        else "N/A"

    )

with col4:

    st.metric(

        "Operating Margin",

        f"{selected_row['operating_profit_margin_pct']:.2f}%"

        if pd.notna(selected_row["operating_profit_margin_pct"])

        else "N/A"

    )

col5, col6, col7, col8 = st.columns(4)

with col5:

    st.metric(

        "Debt / Equity",

        f"{selected_row['debt_to_equity']:.2f}"

        if pd.notna(selected_row["debt_to_equity"])

        else "N/A"

    )

with col6:

    st.metric(

        "Interest Coverage",

        f"{selected_row['interest_coverage']:.2f}"

        if pd.notna(selected_row["interest_coverage"])

        else "N/A"

    )

with col7:

    st.metric(

        "Asset Turnover",

        f"{selected_row['asset_turnover']:.2f}"

        if pd.notna(selected_row["asset_turnover"])

        else "N/A"

    )

with col8:

    st.metric(

        "Free Cash Flow",

        f"{selected_row['free_cash_flow_cr']:.2f}"

        if pd.notna(selected_row["free_cash_flow_cr"])

        else "N/A"

    )

# =============================================================================
# Percentile Rankings
# =============================================================================

st.markdown("---")

st.subheader("Peer Percentile Rankings")

percentiles = get_peer_percentiles(selected_company)

if percentiles.empty:

    st.info("No percentile rankings available.")

else:

    percentiles = percentiles.sort_values("metric")

    percentiles["Percentile"] = (
        percentiles["percentile_rank"] * 100
    ).round(1)

    st.dataframe(
        percentiles[
            [
                "metric",
                "Percentile",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )