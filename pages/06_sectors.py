"""
N100 Financial Intelligence Platform
Sprint 4 - Day 25

Sector Analysis Dashboard

Features
--------
- Sector Selection
- Bubble Chart
- Sector KPIs
- Sector Median Charts

Uses Sprint 3 latest snapshot.
"""

from pathlib import Path
import sys

# =============================================================================
# Project Path
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

# =============================================================================
# Imports
# =============================================================================

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import (
    get_latest_snapshot,
    get_sector_breakdown,
)

# =============================================================================
# Page Config
# =============================================================================

st.set_page_config(
    page_title="Sector Analysis",
    layout="wide",
)

st.title("🌍 Sector Analysis")

st.markdown(
    """
Compare companies inside a sector using
interactive visualisations and median KPIs.
"""
)

# =============================================================================
# Load Snapshot
# =============================================================================

snapshot = get_latest_snapshot()
print(snapshot.columns.tolist())

if snapshot.empty:

    st.error("No financial data available.")

    st.stop()

# =============================================================================
# Required Columns
# =============================================================================

required_columns = [

    "company_id",

    "company_name",

    "broad_sector",

    "sub_sector",

    "sales",

    "return_on_equity_pct",

]

missing = [

    column

    for column in required_columns

    if column not in snapshot.columns

]

if missing:

    st.error(

        f"Snapshot missing columns: {missing}"

    )

    st.stop()


# =============================================================================
# Sidebar
# =============================================================================

st.sidebar.header("Sector")

sector_names = sorted(

    snapshot["broad_sector"]

    .dropna()

    .unique()

)

selected_sector = st.sidebar.selectbox(

    "Broad Sector",

    sector_names,

)

# =============================================================================
# Sector Data
# =============================================================================

sector_df = snapshot[

    snapshot["broad_sector"]

    == selected_sector

].copy()

if sector_df.empty:

    st.warning(

        "No companies available."

    )

    st.stop()

# =============================================================================
# KPI Cards
# =============================================================================

company_count = len(sector_df)

median_roe = sector_df[

    "return_on_equity_pct"

].median()

median_revenue = sector_df[

    "sales"

].median()

market_cap = sector_df[

    "market_cap_crore"

].sum()

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(

        "Companies",

        company_count,

    )

with col2:

    st.metric(

        "Median ROE",

        (

            f"{median_roe:.2f}%"

            if pd.notna(median_roe)

            else "N/A"

        ),

    )

with col3:

    st.metric(

        "Median Revenue",

        (

            f"{median_revenue:,.0f}"

            if pd.notna(median_revenue)

            else "N/A"

        ),

    )

with col4:

    st.metric(

        "Total Market Cap",

        (

            f"{market_cap:,.0f}"

            if pd.notna(market_cap)

            else "N/A"

        ),

    )

# =============================================================================
# Bubble Chart
# =============================================================================

st.markdown("---")

st.subheader("Sector Bubble Analysis")

bubble_df = sector_df.copy()

bubble_df = bubble_df.dropna(
    subset=[
        "sales",
        "return_on_equity_pct",
    ]
)

if bubble_df.empty:

    st.info(
        "No data available for the selected sector."
    )

else:

    fig = px.scatter(

        bubble_df,

        x="sales",

        y="return_on_equity_pct",

        size="market_cap_crore",

        color="sub_sector",

        hover_name="company_name",

        hover_data={

            "company_id": True,

            "sales": ":,.0f",

            "return_on_equity_pct": ":.2f",

            "market_cap_crore": ":,.0f",

            "sub_sector": True,

        },

        size_max=60,

    )

    fig.update_traces(

        textposition="top center",

        marker=dict(

            line=dict(

                width=1,

            ),

            opacity=0.80,

        )

    )

    fig.update_layout(

        height=700,

        template="plotly_white",

        xaxis_title="Revenue",

        yaxis_title="Return on Equity (%)",

        legend_title="Sub Sector",

        margin=dict(

            l=20,

            r=20,

            t=40,

            b=20,

        ),

    )

    st.plotly_chart(

        fig,

        use_container_width=True,

    )

# =============================================================================
# Largest Companies
# =============================================================================

st.markdown("---")

st.subheader("Largest Companies")

largest = (

    sector_df

    .sort_values(

        "market_cap_crore",

        ascending=False,

    )

    .head(10)

)

largest_display = largest[

    [

        "company_name",

        "sub_sector",

        "sales",

        "return_on_equity_pct",

        "market_cap_crore",

    ]

].copy()

largest_display.columns = [

    "Company",

    "Sub Sector",

    "Revenue",

    "ROE %",

    "Market Cap",

]

st.dataframe(

    largest_display,

    use_container_width=True,

    hide_index=True,

)

# =============================================================================
# Sub Sector Distribution
# =============================================================================

st.markdown("---")

st.subheader("Sub Sector Distribution")

sub_sector_counts = (

    sector_df

    .groupby(

        "sub_sector",

        dropna=False,

    )

    .size()

    .reset_index(

        name="Companies"

    )

)

pie = px.pie(

    sub_sector_counts,

    values="Companies",

    names="sub_sector",

    hole=0.45,

)

pie.update_layout(

    height=550,

)

st.plotly_chart(

    pie,

    use_container_width=True,

)

# =============================================================================
# Sector Company Table
# =============================================================================

st.markdown("---")

st.subheader("Companies in Sector")

company_table = sector_df[

    [

        "company_name",

        "sub_sector",

        "sales",

        "return_on_equity_pct",

        "market_cap_crore",

    ]

].copy()

company_table.columns = [

    "Company",

    "Sub Sector",

    "Revenue",

    "ROE %",

    "Market Cap",

]

st.dataframe(

    company_table,

    use_container_width=True,

    hide_index=True,

)

# =============================================================================
# Sector Median KPI Analysis
# =============================================================================

st.markdown("---")

st.subheader("Sector Median KPI Comparison")

median_metrics = {
    "ROE %": "return_on_equity_pct",
    "ROCE %": "roce_percentage",
    "Net Profit Margin %": "net_profit_margin_pct",
    "Operating Margin %": "operating_profit_margin_pct",
    "Debt / Equity": "debt_to_equity",
    "Interest Coverage": "interest_coverage",
    "Asset Turnover": "asset_turnover",
    "Free Cash Flow": "free_cash_flow_cr",
}

median_rows = []

for metric_name, column in median_metrics.items():

    if column not in sector_df.columns:
        continue

    values = sector_df[column].dropna()

    if values.empty:
        continue

    median_rows.append(
        {
            "Metric": metric_name,
            "Median": values.median(),
        }
    )

median_df = pd.DataFrame(median_rows)

if not median_df.empty:

    fig = px.bar(

        median_df,

        x="Metric",

        y="Median",

        text="Median",

    )

    fig.update_traces(

        texttemplate="%{text:.2f}",

        textposition="outside",

    )

    fig.update_layout(

        height=550,

        template="plotly_white",

        xaxis_title="Financial KPI",

        yaxis_title="Median Value",

        margin=dict(

            l=20,

            r=20,

            t=40,

            b=20,

        ),

    )

    st.plotly_chart(

        fig,

        use_container_width=True,

    )

else:

    st.info("Median KPI data unavailable.")

# =============================================================================
# Sector Statistics
# =============================================================================

st.markdown("---")

st.subheader("Sector Statistics")

statistics_rows = []

for metric_name, column in median_metrics.items():

    if column not in sector_df.columns:
        continue

    values = sector_df[column].dropna()

    if values.empty:
        continue

    statistics_rows.append({

        "Metric": metric_name,

        "Minimum": round(values.min(), 2),

        "Median": round(values.median(), 2),

        "Average": round(values.mean(), 2),

        "Maximum": round(values.max(), 2),

    })

statistics_df = pd.DataFrame(statistics_rows)

if not statistics_df.empty:

    st.dataframe(

        statistics_df,

        use_container_width=True,

        hide_index=True,

    )

# =============================================================================
# Export Sector Data
# =============================================================================

st.markdown("---")

csv = company_table.to_csv(index=False).encode("utf-8")

st.download_button(

    label="📥 Download Sector Data (CSV)",

    data=csv,

    file_name=f"{selected_sector}_sector_analysis.csv",

    mime="text/csv",

)

# =============================================================================
# Data Quality Summary
# =============================================================================

st.markdown("---")

st.subheader("Data Quality Summary")

quality_rows = []

for metric_name, column in median_metrics.items():

    if column not in sector_df.columns:
        continue

    quality_rows.append({

        "Metric": metric_name,

        "Available Companies": int(sector_df[column].notna().sum()),

        "Missing Companies": int(sector_df[column].isna().sum()),

    })

quality_df = pd.DataFrame(quality_rows)

if not quality_df.empty:

    st.dataframe(

        quality_df,

        use_container_width=True,

        hide_index=True,

    )

# =============================================================================
# Information
# =============================================================================

st.markdown("---")

st.info(
    """
**Sector Analysis Notes**

• Bubble chart compares Revenue vs Return on Equity.

• Bubble size represents latest Market Capitalization.

• Colours represent individual sub-sectors.

• Median KPI values are calculated using the latest available financial snapshot.

• Missing values are ignored automatically during calculations.

• Dashboard reuses the shared Sprint 3 data loader and dashboard database layer.
"""
)

# =============================================================================
# Footer
# =============================================================================

st.markdown("---")

st.caption(
    "N100 Financial Intelligence Platform • Sprint 4 • Day 25"
)