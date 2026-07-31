"""
N100 Financial Intelligence Platform
Sprint 4 - Day 25

Trend Analysis Dashboard

Features
--------
- Company Selection
- Multi Metric Selection
- 10-Year Historical Trends
- YoY Growth Annotation
- Interactive Plotly Charts

Reuses existing db.py functions.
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
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import (
    get_companies,
    get_company_profile,
    get_pl,
    get_ratios,
)

# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="Trend Analysis",
    layout="wide",
)

st.title("📈 Trend Analysis")

st.markdown(
    """
Analyse long-term financial trends for any company.
Overlay up to three metrics and visualise YoY growth.
    """
)

# =============================================================================
# Load Companies
# =============================================================================

companies = get_companies()

if companies.empty:

    st.error("Unable to load companies.")

    st.stop()

company_lookup = dict(

    zip(

        companies["company_name"],

        companies["id"],

    )

)

# =============================================================================
# Sidebar
# =============================================================================

st.sidebar.header("Trend Settings")

selected_company_name = st.sidebar.selectbox(

    "Company",

    sorted(company_lookup.keys()),

)

selected_company = company_lookup[selected_company_name]

# =============================================================================
# Company Profile
# =============================================================================

profile = get_company_profile(selected_company)

if isinstance(profile, pd.Series):

    company_name = profile["company_name"]

    sector = profile["broad_sector"]

    sub_sector = profile["sub_sector"]

else:

    company_name = profile.iloc[0]["company_name"]

    sector = profile.iloc[0]["broad_sector"]

    sub_sector = profile.iloc[0]["sub_sector"]

left, right = st.columns(2)

with left:

    st.metric(

        "Company",

        company_name,

    )

with right:

    st.metric(

        "Sector",

        sector,

    )

# =============================================================================
# Load Historical Data
# =============================================================================

pl = get_pl(selected_company)

ratios = get_ratios(selected_company)

if pl.empty and ratios.empty:

    st.warning("No historical data available.")

    st.stop()

# =============================================================================
# Prepare Year Columns
# =============================================================================

if not pl.empty:

    pl = pl.copy()

    pl["Year"] = (

        pl["year"]

        .astype(str)

        .str.extract(r"(\d{4})")

        .astype(float)

    )

if not ratios.empty:

    ratios = ratios.copy()

    ratios["Year"] = (

        ratios["year"]

        .astype(str)

        .str.extract(r"(\d{4})")

        .astype(float)

    )

# =============================================================================
# Merge Historical Data
# =============================================================================

history = pd.merge(

    pl,

    ratios,

    on=[

        "company_id",

        "year",

        "Year",

    ],

    how="outer",

)

history = history.sort_values(

    "Year"

)

# =============================================================================
# Metrics Available
# =============================================================================

METRIC_MAP = {

    "Revenue": "sales",

    "Operating Profit": "operating_profit",

    "Net Profit": "net_profit",

    "EPS": "eps",

    "OPM %": "opm_percentage",

    "Net Profit Margin %": "net_profit_margin_pct",

    "ROE %": "return_on_equity_pct",

    "Debt / Equity": "debt_to_equity",

    "Interest Coverage": "interest_coverage",

    "Asset Turnover": "asset_turnover",

    "Free Cash Flow": "free_cash_flow_cr",

}

selected_metrics = st.sidebar.multiselect(

    "Select up to 3 Metrics",

    options=list(METRIC_MAP.keys()),

    default=["Revenue"],

)

# =============================================================================
# Validation
# =============================================================================

if len(selected_metrics) == 0:

    st.info("Please select at least one metric.")

    st.stop()

if len(selected_metrics) > 3:

    st.warning("Maximum of 3 metrics can be selected.")

    st.stop()

# =============================================================================
# Plotly Trend Chart
# =============================================================================

st.markdown("---")

st.subheader("Financial Trend Analysis")

fig = go.Figure()

for metric_name in selected_metrics:

    column = METRIC_MAP[metric_name]

    if column not in history.columns:

        continue

    plot_df = history[
        [
            "Year",
            column,
        ]
    ].copy()

    plot_df = plot_df.dropna()

    if plot_df.empty:

        continue

    # ----------------------------------------------------------
    # YoY Growth Calculation
    # ----------------------------------------------------------

    plot_df["YoY"] = (

        plot_df[column]

        .pct_change()

        * 100

    ).round(1)

    hover_text = []

    for _, row in plot_df.iterrows():

        if pd.isna(row["YoY"]):

            hover_text.append(

                f"{metric_name}<br>"
                f"Value : {row[column]:,.2f}"

            )

        else:

            hover_text.append(

                f"{metric_name}<br>"
                f"Value : {row[column]:,.2f}"
                f"<br>YoY : {row['YoY']:.1f}%"

            )

    fig.add_trace(

        go.Scatter(

            x=plot_df["Year"],

            y=plot_df[column],

            mode="lines+markers+text",

            name=metric_name,

            text=[

                ""

                if pd.isna(v)

                else f"{v:.1f}%"

                for v in plot_df["YoY"]

            ],

            textposition="top center",

            hovertext=hover_text,

            hoverinfo="text",

            marker=dict(

                size=8,

            ),

            line=dict(

                width=3,

            ),

        )

    )

# =============================================================================
# Layout
# =============================================================================

fig.update_layout(

    height=650,

    template="plotly_white",

    hovermode="x unified",

    legend=dict(

        orientation="h",

        yanchor="bottom",

        y=1.02,

        xanchor="right",

        x=1,

    ),

    xaxis=dict(

        title="Year",

        dtick=1,

    ),

    yaxis=dict(

        title="Metric Value",

    ),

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
# Latest Metric Snapshot
# =============================================================================

st.markdown("---")

st.subheader("Latest Values")

latest_year = history["Year"].max()

latest = history[
    history["Year"] == latest_year
]

if not latest.empty:

    latest = latest.iloc[0]

    cols = st.columns(len(selected_metrics))

    for i, metric in enumerate(selected_metrics):

        column = METRIC_MAP[metric]

        value = latest.get(column, np.nan)

        with cols[i]:

            st.metric(

                metric,

                (

                    f"{value:,.2f}"

                    if pd.notna(value)

                    else "N/A"

                ),

            )

# =============================================================================
# Historical Summary
# =============================================================================

st.markdown("---")

st.subheader("Historical Statistics")

summary_rows = []

for metric in selected_metrics:

    column = METRIC_MAP[metric]

    if column not in history.columns:

        continue

    values = history[column].dropna()

    if values.empty:

        continue

    summary_rows.append({

        "Metric": metric,

        "Minimum": round(values.min(), 2),

        "Maximum": round(values.max(), 2),

        "Average": round(values.mean(), 2),

        "Latest": round(values.iloc[-1], 2),

    })

summary_df = pd.DataFrame(summary_rows)

if not summary_df.empty:

    st.dataframe(

        summary_df,

        use_container_width=True,

        hide_index=True,

    )

else:

    st.info("No statistics available.")

# =============================================================================
# Historical Data Table
# =============================================================================

st.markdown("---")

st.subheader("Historical Data")

display_columns = ["Year"]

for metric in selected_metrics:

    column = METRIC_MAP[metric]

    if column in history.columns:

        display_columns.append(column)

history_table = history[display_columns].copy()

rename_map = {
    METRIC_MAP[name]: name
    for name in selected_metrics
}

history_table = history_table.rename(columns=rename_map)

history_table = history_table.sort_values(
    "Year"
).reset_index(drop=True)

st.dataframe(
    history_table,
    use_container_width=True,
    hide_index=True,
)

# =============================================================================
# Download CSV
# =============================================================================

csv = history_table.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Trend Data (CSV)",
    data=csv,
    file_name=f"{selected_company}_trend_analysis.csv",
    mime="text/csv",
)

# =============================================================================
# Data Availability Summary
# =============================================================================

st.markdown("---")

st.subheader("Data Availability")

available_years = history["Year"].dropna().nunique()

first_year = int(history["Year"].min())

last_year = int(history["Year"].max())

left, middle, right = st.columns(3)

with left:

    st.metric(
        "Years Available",
        available_years,
    )

with middle:

    st.metric(
        "First Year",
        first_year,
    )

with right:

    st.metric(
        "Latest Year",
        last_year,
    )

# =============================================================================
# Missing Data Check
# =============================================================================

missing_summary = []

for metric in selected_metrics:

    column = METRIC_MAP[metric]

    if column not in history.columns:

        continue

    missing = history[column].isna().sum()

    available = history[column].notna().sum()

    missing_summary.append({

        "Metric": metric,

        "Available Years": available,

        "Missing Years": missing,

    })

missing_df = pd.DataFrame(missing_summary)

if not missing_df.empty:

    st.markdown("---")

    st.subheader("Missing Data Summary")

    st.dataframe(

        missing_df,

        use_container_width=True,

        hide_index=True,

    )

# =============================================================================
# Notes
# =============================================================================

st.markdown("---")

st.info(
    """
**Notes**

• Historical trends are built using Profit & Loss and Financial Ratio data.

• Up to three metrics can be compared simultaneously.

• YoY percentages are calculated from available historical values.

• Missing years are ignored automatically to prevent chart failures.

• All calculations reuse existing dashboard data loaders and do not duplicate business logic.
"""
)

# =============================================================================
# Footer
# =============================================================================

st.markdown("---")

st.caption(
    "N100 Financial Intelligence Platform • Sprint 4 • Day 25"
)