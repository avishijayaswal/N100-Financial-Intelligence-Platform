"""
N100 Financial Intelligence Platform
Sprint 4 - Day 23

Company Profile Dashboard
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from src.dashboard.utils.db import (
    get_company_dashboard,
    search_companies,
)

# =============================================================================
# Page Configuration
# =============================================================================

st.title("🏢 Company Profile")

st.caption(
    "Search any Nifty 100 company and explore its financial profile."
)

st.divider()

# =============================================================================
# Load Company List
# =============================================================================

companies = search_companies()

if companies.empty:
    st.error("Company master could not be loaded.")
    st.stop()

# =============================================================================
# Company Search
# =============================================================================

companies["display_name"] = (
    companies["id"].astype(str)
    + " — "
    + companies["company_name"]
)

selected_company = st.selectbox(
    "Search Company",
    options=companies["display_name"].tolist(),
    index=0,
)

company_id = companies.loc[
    companies["display_name"] == selected_company,
    "id"
].iloc[0]

# =============================================================================
# Load Dashboard Data
# =============================================================================

dashboard = get_company_dashboard(company_id)

profile = dashboard["profile"]
ratios = dashboard["ratios"]
profit_loss = dashboard["profit_loss"]
pros_cons = dashboard["pros_cons"]
market = dashboard["market"]

# =============================================================================
# Validation
# =============================================================================

if profile is None or len(profile) == 0:

    st.warning(
        "Ticker not found — please try another."
    )

    st.stop()

# =============================================================================
# Company Header
# =============================================================================

left, right = st.columns([1, 5])

with left:

    logo = profile["company_logo"]

    if pd.notna(logo):

        st.image(
            logo,
            width=110,
        )

with right:

    st.subheader(profile["company_name"])

    st.write(
        f"**Ticker:** {profile['id']}"
    )

    st.write(
        f"**Sector:** {profile['broad_sector']}"
    )

    st.write(
        f"**Sub-sector:** {profile['sub_sector']}"
    )

st.markdown("### About Company")

about = profile["about_company"]

if pd.notna(about):

    st.write(about)

else:

    st.info("Company description unavailable.")

# =============================================================================
# External Links
# =============================================================================

link1, link2, link3 = st.columns(3)

with link1:

    if pd.notna(profile["website"]):

        st.link_button(
            "🌐 Website",
            profile["website"],
            use_container_width=True,
        )

with link2:

    if pd.notna(profile["nse_profile"]):

        st.link_button(
            "NSE Profile",
            profile["nse_profile"],
            use_container_width=True,
        )

with link3:

    if pd.notna(profile["bse_profile"]):

        st.link_button(
            "BSE Profile",
            profile["bse_profile"],
            use_container_width=True,
        )

st.divider()

# =============================================================================
# Latest KPI Values
# =============================================================================

if ratios.empty:

    st.warning("Financial ratios unavailable.")

    st.stop()

latest = ratios.iloc[-1]

def metric_value(value, suffix=""):

    if pd.isna(value):

        return "N/A"

    if isinstance(value, (float, np.floating)):

        return f"{value:.2f}{suffix}"

    return f"{value}{suffix}"

# =============================================================================
# KPI Cards
# =============================================================================

c1, c2, c3 = st.columns(3)

with c1:

    st.metric(
        "ROE",
        metric_value(
            latest["return_on_equity_pct"],
            "%",
        ),
    )

with c2:

    st.metric(
        "ROCE",
        metric_value(
            profile["roce_percentage"],
            "%",
        ),
    )

with c3:

    st.metric(
        "Net Profit Margin",
        metric_value(
            latest["net_profit_margin_pct"],
            "%",
        ),
    )

c4, c5, c6 = st.columns(3)

with c4:

    st.metric(
        "Debt / Equity",
        metric_value(
            latest["debt_to_equity"],
        ),
    )

with c5:

    st.metric(
        "Revenue CAGR (5Y)",
        metric_value(
            latest["revenue_cagr_5yr"],
            "%",
        ),
    )

with c6:

    st.metric(
        "Latest Free Cash Flow",
        metric_value(
            latest["free_cash_flow_cr"],
            " Cr",
        ),
    )

st.divider()

# =============================================================================
# Revenue & Net Profit Charts
# =============================================================================

if not profit_loss.empty:

    chart_df = profit_loss.copy()

    chart_df["year_number"] = (
        chart_df["year"]
        .astype(str)
        .str.extract(r"(\d{4})")
        .astype(float)
    )

    chart_df = chart_df.sort_values(
        "year_number"
    )

    left_chart, right_chart = st.columns(2)

    # -------------------------------------------------------------------------
    # Revenue
    # -------------------------------------------------------------------------

    with left_chart:

        st.subheader("Revenue (10 Years)")

        fig = px.bar(
            chart_df,
            x="year",
            y="sales",
            text="sales",
        )

        fig.update_traces(
            textposition="outside",
        )

        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Revenue (Cr)",
            height=450,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # -------------------------------------------------------------------------
    # Net Profit
    # -------------------------------------------------------------------------

    with right_chart:

        st.subheader("Net Profit (10 Years)")

        fig = px.bar(
            chart_df,
            x="year",
            y="net_profit",
            text="net_profit",
        )

        fig.update_traces(
            textposition="outside",
        )

        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Net Profit (Cr)",
            height=450,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

else:

    st.info(
        "Historical Profit & Loss data unavailable."
    )

st.divider()

# =============================================================================
# ROE / ROCE Trend
# =============================================================================
if not ratios.empty:

    trend_df = ratios.copy()

    trend_df["year_number"] = (
        trend_df["year"]
        .astype(str)
        .str.extract(r"(\d{4})")
        .astype(float)
    )

    trend_df = trend_df.sort_values("year_number")

    fig = go.Figure()

    # -------------------------------------------------------------------------
    # ROE
    # -------------------------------------------------------------------------

    fig.add_trace(

        go.Scatter(

            x=trend_df["year"],

            y=trend_df["return_on_equity_pct"],

            mode="lines+markers",

            name="ROE",

            yaxis="y1",
        )
    )

    # -------------------------------------------------------------------------
    # ROCE
    # -------------------------------------------------------------------------

    if "roce_percentage" in trend_df.columns:

        roce_values = trend_df["roce_percentage"]

    else:

        roce_values = [profile["roce_percentage"]] * len(trend_df)

    fig.add_trace(

        go.Scatter(

            x=trend_df["year"],

            y=roce_values,

            mode="lines+markers",

            name="ROCE",

            yaxis="y2",
        )
    )

    fig.update_layout(

        title="ROE & ROCE Trend",

        xaxis=dict(
            title="Year",
        ),

        yaxis=dict(

            title="ROE (%)",
        ),

        yaxis2=dict(

            title="ROCE (%)",

            overlaying="y",

            side="right",
        ),

        hovermode="x unified",

        height=500,
    )

    st.plotly_chart(

        fig,

        use_container_width=True,
    )

else:

    st.info("Historical ratio data unavailable.")

st.divider()

# =============================================================================
# Latest Market Valuation
# =============================================================================

st.subheader("Latest Market Valuation")

if not market.empty:

    valuation = market.iloc[0]

    v1, v2, v3, v4 = st.columns(4)

    with v1:

        st.metric(
            "Market Cap",
            metric_value(
                valuation["market_cap_crore"],
                " Cr",
            ),
        )

    with v2:

        st.metric(
            "P/E",
            metric_value(
                valuation["pe_ratio"],
            ),
        )

    with v3:

        st.metric(
            "P/B",
            metric_value(
                valuation["pb_ratio"],
            ),
        )

    with v4:

        st.metric(
            "Dividend Yield",
            metric_value(
                valuation["dividend_yield_pct"],
                "%",
            ),
        )

else:

    st.info(
        "Market valuation data unavailable."
    )

st.divider()

# =============================================================================
# Pros & Cons
# =============================================================================

left, right = st.columns(2)

with left:

    st.subheader("✅ Pros")

    if not pros_cons.empty:

        pros = (
            pros_cons["pros"]
            .dropna()
            .astype(str)
            .tolist()
        )

        if len(pros) == 0:

            st.info("No pros available.")

        else:

            for item in pros:

                if item.strip():

                    st.success(item)

    else:

        st.info("No pros available.")

with right:

    st.subheader("❌ Cons")

    if not pros_cons.empty:

        cons = (
            pros_cons["cons"]
            .dropna()
            .astype(str)
            .tolist()
        )

        if len(cons) == 0:

            st.info("No cons available.")

        else:

            for item in cons:

                if item.strip():

                    st.error(item)

    else:

        st.info("No cons available.")

st.divider()

# =============================================================================
# Data Availability
# =============================================================================

years_available = len(ratios)

if years_available < 10:

    st.warning(

        f"Only {years_available} financial years are available for this company."
    )

else:

    st.success(

        f"{years_available} years of historical financial data loaded successfully."
    )

# =============================================================================
# Footer
# =============================================================================

st.caption(
    "N100 Financial Intelligence Platform • Sprint 4 • Company Profile Dashboard"
)