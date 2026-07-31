"""
N100 Financial Intelligence Platform
Sprint 4 - Day 25

Capital Allocation Dashboard

Features
--------
- Capital Allocation Treemap
- Pattern Summary
- Company Drill-down
- CSV Export

Uses generated output/capital_allocation.csv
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

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import (
    get_latest_snapshot,
)

# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="Capital Allocation",
    layout="wide",
)

st.title("🌳 Capital Allocation Map")

st.markdown(
    """
Visualise how companies allocate capital using
cash-flow pattern classification from Sprint 3.
"""
)

# =============================================================================
# Load Snapshot
# =============================================================================

snapshot = get_latest_snapshot()

if snapshot.empty:

    st.error("Unable to load latest snapshot.")

    st.stop()

# =============================================================================
# Load Capital Allocation Report
# =============================================================================

capital_file = (

    PROJECT_ROOT

    / "output"

    / "capital_allocation.csv"

)

if not capital_file.exists():

    st.error(

        "capital_allocation.csv not found.\n\n"
        "Run generate_capital_allocation.py first."

    )

    st.stop()

capital = pd.read_csv(capital_file)

# =============================================================================
# Latest Year Only
# =============================================================================

capital["year_numeric"] = (

    capital["year"]

    .astype(str)

    .str.extract(r"(\d{4})")

    .astype(float)

)

capital = (

    capital

    .sort_values("year_numeric")

    .groupby("company_id", as_index=False)

    .tail(1)

)

capital = capital.drop(

    columns="year_numeric"

)

# =============================================================================
# Merge Snapshot
# =============================================================================

merge_columns = [

    "company_id",

    "company_name",

    "broad_sector",

    "sub_sector",

    "market_cap_crore",

    "return_on_equity_pct",

    "free_cash_flow_cr",

]

available_columns = [

    c

    for c in merge_columns

    if c in snapshot.columns

]

capital = capital.merge(

    snapshot[available_columns],

    on="company_id",

    how="left",

)

# =============================================================================
# Sidebar
# =============================================================================

st.sidebar.header("Capital Allocation")

patterns = sorted(

    capital["pattern_label"]

    .dropna()

    .unique()

)

selected_pattern = st.sidebar.selectbox(

    "Pattern",

    ["All"] + patterns,

)

if selected_pattern != "All":

    capital = capital[

        capital["pattern_label"]

        == selected_pattern

    ]

if capital.empty:

    st.warning(

        "No companies available."

    )

    st.stop()

# =============================================================================
# KPI Cards
# =============================================================================

company_count = len(capital)

pattern_count = capital["pattern_label"].nunique()

median_roe = capital[

    "return_on_equity_pct"

].median()

total_market_cap = capital[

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

        "Patterns",

        pattern_count,

    )

with col3:

    st.metric(

        "Median ROE",

        (

            f"{median_roe:.2f}%"

            if pd.notna(median_roe)

            else "N/A"

        ),

    )

with col4:

    st.metric(

        "Total Market Cap",

        (

            f"{total_market_cap:,.0f}"

            if pd.notna(total_market_cap)

            else "N/A"

        ),

    )

# =============================================================================
# Capital Allocation Treemap
# =============================================================================

st.markdown("---")

st.subheader("Capital Allocation Treemap")

treemap_df = capital.copy()

treemap_df["market_cap_crore"] = (
    treemap_df["market_cap_crore"]
    .fillna(1)
    .clip(lower=1)
)

fig = px.treemap(

    treemap_df,

    path=[
        "pattern_label",
        "company_name",
    ],

    values="market_cap_crore",

    color="pattern_label",

    hover_data={
        "company_name": True,
        "broad_sector": True,
        "sub_sector": True,
        "market_cap_crore": ":,.0f",
        "return_on_equity_pct": ":.2f",
        "free_cash_flow_cr": ":,.0f",
    },

)

fig.update_layout(

    height=700,

    margin=dict(

        l=10,
        r=10,
        t=40,
        b=10,

    )

)

st.plotly_chart(

    fig,

    use_container_width=True,

)

# =============================================================================
# Pattern Summary
# =============================================================================

st.markdown("---")

st.subheader("Pattern Summary")

summary = (

    capital

    .groupby(

        "pattern_label",

        dropna=False,

    )

    .agg(

        Companies=(

            "company_id",

            "count",

        ),

        Median_ROE=(

            "return_on_equity_pct",

            "median",

        ),

        Avg_FCF=(

            "free_cash_flow_cr",

            "mean",

        ),

        Total_Market_Cap=(

            "market_cap_crore",

            "sum",

        ),

    )

    .reset_index()

)

summary = summary.rename(

    columns={

        "pattern_label": "Pattern",

        "Median_ROE": "Median ROE",

        "Avg_FCF": "Average FCF",

        "Total_Market_Cap": "Total Market Cap",

    }

)

st.dataframe(

    summary,

    use_container_width=True,

    hide_index=True,

)

# =============================================================================
# Company Drill-down
# =============================================================================

st.markdown("---")

st.subheader("Companies")

company_options = sorted(

    capital["company_name"]

    .dropna()

    .unique()

)

selected_company = st.selectbox(

    "Select Company",

    company_options,

)

company = capital[
    capital["company_name"] == selected_company
]

if not company.empty:

    company = company.iloc[0]

    left, right = st.columns(2)

    with left:

        st.metric(

            "Pattern",

            company["pattern_label"],

        )

        st.metric(

            "Sector",

            company["broad_sector"],

        )

        st.metric(

            "Sub Sector",

            company["sub_sector"],

        )

    with right:

        roe = company.get(

            "return_on_equity_pct",

            None,

        )

        market_cap = company.get(

            "market_cap_crore",

            None,

        )

        fcf = company.get(

            "free_cash_flow_cr",

            None,

        )

        st.metric(

            "ROE",

            (

                f"{roe:.2f}%"

                if pd.notna(roe)

                else "N/A"

            ),

        )

        st.metric(

            "Market Cap",

            (

                f"{market_cap:,.0f}"

                if pd.notna(market_cap)

                else "N/A"

            ),

        )

        st.metric(

            "Free Cash Flow",

            (

                f"{fcf:,.0f}"

                if pd.notna(fcf)

                else "N/A"

            ),

        )

# =============================================================================
# Complete Company Table
# =============================================================================

st.markdown("---")

st.subheader("Company Details")

display_columns = [
    "company_id",
    "company_name",
    "pattern_label",
    "broad_sector",
    "sub_sector",
    "market_cap_crore",
    "return_on_equity_pct",
    "free_cash_flow_cr",
]

display_columns = [
    col
    for col in display_columns
    if col in capital.columns
]

company_table = capital[display_columns].copy()

company_table = company_table.sort_values(
    by=["pattern_label", "company_name"]
)

st.dataframe(
    company_table,
    use_container_width=True,
    hide_index=True,
)

# =============================================================================
# Pattern Distribution
# =============================================================================

st.markdown("---")

st.subheader("Pattern Distribution")

distribution = (
    capital["pattern_label"]
    .value_counts()
    .reset_index()
)

distribution.columns = [
    "Pattern",
    "Companies",
]

fig = px.bar(

    distribution,

    x="Pattern",

    y="Companies",

    text="Companies",

    color="Pattern",

)

fig.update_traces(

    textposition="outside",

)

fig.update_layout(

    height=500,

    template="plotly_white",

    showlegend=False,

    xaxis_title="Capital Allocation Pattern",

    yaxis_title="Number of Companies",

)

st.plotly_chart(

    fig,

    use_container_width=True,

)

# =============================================================================
# Download CSV
# =============================================================================

st.markdown("---")

csv = company_table.to_csv(index=False).encode("utf-8")

st.download_button(

    label="📥 Download Capital Allocation Data",

    data=csv,

    file_name="capital_allocation_dashboard.csv",

    mime="text/csv",

)

# =============================================================================
# Pattern Explanations
# =============================================================================

st.markdown("---")

st.subheader("Capital Allocation Pattern Guide")

pattern_info = pd.DataFrame(

    [

        {
            "Pattern": "Shareholder Returns",
            "Meaning": "Strong operating cash flow with surplus cash returned to shareholders."
        },

        {
            "Pattern": "Reinvestor",
            "Meaning": "Healthy operating cash flow reinvested back into the business."
        },

        {
            "Pattern": "Cash Accumulator",
            "Meaning": "Generating positive cash across all activities while building reserves."
        },

        {
            "Pattern": "Growth Funded by Debt",
            "Meaning": "Expansion primarily financed through borrowing."
        },

        {
            "Pattern": "Liquidating Assets",
            "Meaning": "Selling assets while maintaining positive operating cash."
        },

        {
            "Pattern": "Distress Signal",
            "Meaning": "Negative operating cash supported by financing and asset sales."
        },

        {
            "Pattern": "Mixed",
            "Meaning": "Operating cash is positive with simultaneous investment and financing."
        },

        {
            "Pattern": "Pre-Revenue",
            "Meaning": "Negative cash flows across operating, investing and financing activities."
        },

        {
            "Pattern": "Other",
            "Meaning": "Rare cash flow combination not covered by the standard classification."
        },

    ]

)

st.dataframe(

    pattern_info,

    use_container_width=True,

    hide_index=True,

)

# =============================================================================
# Dashboard Notes
# =============================================================================

st.markdown("---")

st.info(
    """
### Dashboard Notes

- Capital allocation patterns are **not calculated in this dashboard**.

- The dashboard reuses the existing Sprint 3 output:

    `output/capital_allocation.csv`

- Pattern classification comes from:

    `calculate_capital_allocation_pattern()`

- Market Capitalization, ROE and Free Cash Flow are loaded from the
  latest financial snapshot.

- Missing values are handled automatically.
"""
)

# =============================================================================
# Footer
# =============================================================================

st.markdown("---")

st.caption(
    "N100 Financial Intelligence Platform • Sprint 4 • Day 25"
)