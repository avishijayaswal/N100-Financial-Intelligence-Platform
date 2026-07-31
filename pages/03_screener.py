"""
N100 Financial Intelligence Platform
Sprint 4 - Day 24

Financial Screener Dashboard

This page wraps the completed Sprint 3 Screener Engine inside
an interactive Streamlit dashboard.

Features
--------
- Preset Screeners
- Custom Screener
- Live Filtering
- CSV Export
"""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

import streamlit as st
import pandas as pd

from src.dashboard.utils.db import (
    get_latest_snapshot,
)

from src.screener.engine import (
    create_config,
    run_screener,
)

from src.screener.presets import (
    quality_compounder,
    value_pick,
    growth_accelerator,
    dividend_champion,
    debt_free_blue_chip,
    momentum,
)

# =============================================================================
# Page Configuration
# =============================================================================

st.title("Financial Screener")

st.caption(
    "Filter Nifty 100 companies using the completed Sprint 3 Screener Engine."
)

# =============================================================================
# Session State
# =============================================================================

DEFAULT_FILTERS = {

    "roe_min":15,

    "debt_to_equity_max":1,

    "free_cash_flow_min":0,

    "revenue_cagr_5yr_min":10,

    "pat_cagr_5yr_min":10,

    "operating_profit_margin_min":15,

    "pe_ratio_max":25,

    "pb_ratio_max":3,

    "dividend_yield_min":1,

    "interest_coverage_min":3,
}

for key, value in DEFAULT_FILTERS.items():

    if key not in st.session_state:

        st.session_state[key] = value

# =============================================================================
# Sidebar
# =============================================================================

st.sidebar.header("Screener Filters")

preset = st.sidebar.selectbox(

    "Choose Screener",

    [

        "Custom",

        "Quality Compounder",

        "Value Pick",

        "Growth Accelerator",

        "Dividend Champion",

        "Debt-Free Blue Chip",

        "Momentum",

    ],

)

# =============================================================================
# Preset Mode
# =============================================================================

results = pd.DataFrame()

if preset == "Quality Compounder":

    results = quality_compounder()

elif preset == "Value Pick":

    results = value_pick()

elif preset == "Growth Accelerator":

    results = growth_accelerator()

elif preset == "Dividend Champion":

    results = dividend_champion()

elif preset == "Debt-Free Blue Chip":

    results = debt_free_blue_chip()

elif preset == "Momentum":

    results = momentum()

# =============================================================================
# Custom Mode
# =============================================================================

if preset == "Custom":

    st.sidebar.markdown("---")

    st.sidebar.subheader("Enable Filters")

    enable_roe = st.sidebar.checkbox(
        "ROE",
        value=False,
    )

    enable_de = st.sidebar.checkbox(
        "Debt / Equity",
        value=False,
    )

    enable_fcf = st.sidebar.checkbox(
        "Free Cash Flow",
        value=False,
    )

    enable_rev = st.sidebar.checkbox(
        "Revenue CAGR",
        value=False,
    )

    enable_pat = st.sidebar.checkbox(
        "PAT CAGR",
        value=False,
    )

    enable_opm = st.sidebar.checkbox(
        "Operating Margin",
        value=False,
    )

    enable_pe = st.sidebar.checkbox(
        "PE Ratio",
        value=False,
    )

    enable_pb = st.sidebar.checkbox(
        "PB Ratio",
        value=False,
    )

    enable_dividend = st.sidebar.checkbox(
        "Dividend Yield",
        value=False,
    )

    enable_icr = st.sidebar.checkbox(
        "Interest Coverage",
        value=False,
    )

    st.sidebar.markdown("---")

    st.sidebar.subheader("Thresholds")

    roe_min = st.sidebar.slider(
        "Minimum ROE (%)",
        0.0,
        50.0,
        float(st.session_state["roe_min"]),
    )

    debt_max = st.sidebar.slider(
        "Maximum Debt / Equity",
        0.0,
        5.0,
        float(st.session_state["debt_to_equity_max"]),
    )

    fcf_min = st.sidebar.number_input(
        "Minimum Free Cash Flow",
        value=float(st.session_state["free_cash_flow_min"]),
    )

    revenue_min = st.sidebar.slider(
        "Minimum Revenue CAGR (%)",
        -20.0,
        50.0,
        float(st.session_state["revenue_cagr_5yr_min"]),
    )

    pat_min = st.sidebar.slider(
        "Minimum PAT CAGR (%)",
        -20.0,
        50.0,
        float(st.session_state["pat_cagr_5yr_min"]),
    )

    opm_min = st.sidebar.slider(
        "Minimum OPM (%)",
        0.0,
        60.0,
        float(st.session_state["operating_profit_margin_min"]),
    )

    pe_max = st.sidebar.slider(
        "Maximum PE",
        0.0,
        100.0,
        float(st.session_state["pe_ratio_max"]),
    )

    pb_max = st.sidebar.slider(
        "Maximum PB",
        0.0,
        20.0,
        float(st.session_state["pb_ratio_max"]),
    )

    dividend_min = st.sidebar.slider(
        "Minimum Dividend Yield",
        0.0,
        10.0,
        float(st.session_state["dividend_yield_min"]),
    )

    icr_min = st.sidebar.slider(
        "Minimum Interest Coverage",
        0.0,
        30.0,
        float(st.session_state["interest_coverage_min"]),
    )

    overrides = {}

    if enable_roe:
        overrides["roe_min"] = roe_min

    if enable_de:
        overrides["debt_to_equity_max"] = debt_max

    if enable_fcf:
        overrides["free_cash_flow_min"] = fcf_min

    if enable_rev:
        overrides["revenue_cagr_5yr_min"] = revenue_min

    if enable_pat:
        overrides["pat_cagr_5yr_min"] = pat_min

    if enable_opm:
        overrides["operating_profit_margin_min"] = opm_min

    if enable_pe:
        overrides["pe_ratio_max"] = pe_max

    if enable_pb:
        overrides["pb_ratio_max"] = pb_max

    if enable_dividend:
        overrides["dividend_yield_min"] = dividend_min

    if enable_icr:
        overrides["interest_coverage_min"] = icr_min

    if len(overrides) == 0:

        results = get_latest_snapshot()

    else:

        config = create_config(overrides)

        results = run_screener(config)

# =============================================================================
# Dashboard Summary
# =============================================================================

st.markdown("---")

total_companies = len(get_latest_snapshot())
matching_companies = len(results)

coverage = (
    (matching_companies / total_companies) * 100
    if total_companies > 0
    else 0
)

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Companies Matching Filters",
        matching_companies,
    )

with col2:

    st.metric(
        "Coverage",
        f"{coverage:.1f}%",
    )

st.markdown("---")

# =============================================================================
# Matching Companies
# =============================================================================

st.subheader("Matching Companies")

if results.empty:

    st.warning(
        "No companies match the selected filters."
    )

    st.stop()

# =============================================================================
# Display Columns
# =============================================================================

preferred_columns = [

    "company_id",
    "company_name",
    "broad_sector",

    "composite_quality_score",

    "return_on_equity_pct",
    "debt_to_equity",

    "free_cash_flow_cr",

    "revenue_cagr_5yr",
    "pat_cagr_5yr",

    "operating_profit_margin_pct",

    "pe_ratio",
    "pb_ratio",

    "dividend_yield_pct",

    "interest_coverage",

]

display_columns = [

    column
    for column in preferred_columns
    if column in results.columns

]

display_df = results[display_columns].copy()

# =============================================================================
# Results Table
# =============================================================================

st.dataframe(

    display_df,

    use_container_width=True,

    hide_index=True,

)

# =============================================================================
# CSV Download
# =============================================================================

csv = display_df.to_csv(index=False).encode("utf-8")

st.download_button(

    label="📥 Download Results as CSV",

    data=csv,

    file_name="screener_results.csv",

    mime="text/csv",

)

# =============================================================================
# Footer
# =============================================================================

st.caption(

    f"Showing {matching_companies:,} of {total_companies:,} Nifty 100 companies."

)

