"""
N100 Financial Intelligence Platform
Sprint 4 - Day 22

Dashboard Database Utilities

This module provides cached database access functions for the
Streamlit dashboard.

Every public query function uses Streamlit caching to minimise
database reads.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

from src.utils.data_loader import load_latest_company_data

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATABASE_PATH = PROJECT_ROOT / "nifty100.db"


# =============================================================================
# Database Connection
# =============================================================================


def get_connection():
    """
    Create SQLite connection.

    Returns
    -------
    sqlite3.Connection
    """

    return sqlite3.connect(DATABASE_PATH)


# =============================================================================
# Generic Query Executor
# =============================================================================


def execute_query(query, params=None):
    """
    Execute SQL query and return DataFrame.

    Parameters
    ----------
    query : str

    params : tuple | None

    Returns
    -------
    pandas.DataFrame
    """

    conn = get_connection()

    try:

        dataframe = pd.read_sql_query(
            query,
            conn,
            params=params,
        )

    finally:

        conn.close()

    return dataframe


# =============================================================================
# Companies
# =============================================================================


@st.cache_data(ttl=600)
def get_companies():
    """
    Load all companies.

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT
        c.id,
        c.company_name,
        c.company_logo,
        c.about_company,
        c.website,
        c.nse_profile,
        c.bse_profile,
        c.face_value,
        c.book_value,
        c.roce_percentage,
        c.roe_percentage,
        s.broad_sector,
        s.sub_sector
    FROM companies c

    LEFT JOIN sectors s
        ON c.id = s.company_id

    ORDER BY c.company_name
    """

    return execute_query(query)


# =============================================================================
# Financial Ratios
# =============================================================================


@st.cache_data(ttl=600)
def get_ratios(
    ticker,
    year=None,
):
    """
    Load financial ratios.

    Parameters
    ----------
    ticker : str

    year : str | None

    Returns
    -------
    pandas.DataFrame
    """

    if year is None:

        query = """
        SELECT *
        FROM financial_ratios
        WHERE company_id = ?

        ORDER BY
            CAST(
                substr(year,-4)
                AS INTEGER
            )
        """

        return execute_query(
            query,
            (ticker,),
        )

    query = """
    SELECT *
    FROM financial_ratios

    WHERE
        company_id = ?
        AND year = ?
    """

    return execute_query(
        query,
        (
            ticker,
            year,
        ),
    )


# =============================================================================
# Profit & Loss
# =============================================================================


@st.cache_data(ttl=600)
def get_pl(
    ticker,
):
    """
    Load Profit & Loss history.
    """

    query = """
    SELECT *

    FROM profitandloss

    WHERE company_id = ?

    ORDER BY
        CAST(
            substr(year,-4)
            AS INTEGER
        )
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Balance Sheet
# =============================================================================


@st.cache_data(ttl=600)
def get_bs(
    ticker,
):
    """
    Load Balance Sheet history.
    """

    query = """
    SELECT *

    FROM balancesheet

    WHERE company_id = ?

    ORDER BY
        CAST(
            substr(year,-4)
            AS INTEGER
        )
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Cash Flow
# =============================================================================


@st.cache_data(ttl=600)
def get_cf(
    ticker,
):
    """
    Load Cash Flow history.

    Parameters
    ----------
    ticker : str

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT *

    FROM cashflow

    WHERE company_id = ?

    ORDER BY
        CAST(
            substr(year,-4)
            AS INTEGER
        )
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Sectors
# =============================================================================


@st.cache_data(ttl=600)
def get_sectors():
    """
    Load sector information.

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT
        company_id,
        broad_sector,
        sub_sector,
        index_weight_pct,
        market_cap_category
    FROM sectors

    ORDER BY
        broad_sector,
        sub_sector,
        company_id
    """

    return execute_query(query)


# =============================================================================
# Peer Groups
# =============================================================================


@st.cache_data(ttl=600)
def get_peers(
    group_name,
):
    """
    Load companies belonging to one peer group.

    Parameters
    ----------
    group_name : str

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT
        p.company_id,
        c.company_name,
        p.peer_group_name,
        p.is_benchmark

    FROM peer_groups p

    LEFT JOIN companies c
        ON p.company_id = c.id

    WHERE
        p.peer_group_name = ?

    ORDER BY
        c.company_name
    """

    return execute_query(
        query,
        (group_name,),
    )


# =============================================================================
# Documents
# =============================================================================


@st.cache_data(ttl=600)
def get_documents(
    ticker,
):
    """
    Load available annual reports.

    Parameters
    ----------
    ticker : str

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT
        Year,
        Annual_Report

    FROM documents

    WHERE
        company_id = ?

    ORDER BY
        Year DESC
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Pros & Cons
# =============================================================================


@st.cache_data(ttl=600)
def get_pros_cons(
    ticker,
):
    """
    Load company pros and cons.

    Parameters
    ----------
    ticker : str

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT
        pros,
        cons

    FROM prosandcons

    WHERE company_id = ?
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Analysis
# =============================================================================


@st.cache_data(ttl=600)
def get_analysis(
    ticker,
):
    """
    Load analysis metrics.

    Parameters
    ----------
    ticker : str

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT *

    FROM analysis

    WHERE company_id = ?
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Latest Market Valuation
# =============================================================================


@st.cache_data(ttl=600)
def get_market_data(
    ticker,
):
    """
    Load latest market valuation data.

    Parameters
    ----------
    ticker : str

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT *

    FROM market_cap

    WHERE company_id = ?

    ORDER BY
        CAST(
            substr(year,-4)
            AS INTEGER
        ) DESC

    LIMIT 1
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Latest Financial Snapshot
# =============================================================================


@st.cache_data(ttl=600)
def get_latest_snapshot():
    """
    Return latest financial snapshot using the
    shared Sprint 3 data loader.
    """

    return load_latest_company_data().copy()


# =============================================================================
# Peer Percentiles
# =============================================================================


@st.cache_data(ttl=600)
def get_peer_percentiles(
    ticker,
):
    """
    Load peer percentile rankings for a company.

    Parameters
    ----------
    ticker : str

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT
        metric,
        value,
        percentile_rank,
        peer_group_name,
        year

    FROM peer_percentiles

    WHERE company_id = ?

    ORDER BY metric
    """

    return execute_query(
        query,
        (ticker,),
    )


# =============================================================================
# Peer Group Names
# =============================================================================


@st.cache_data(ttl=600)
def get_peer_groups():
    """
    Return all available peer groups.

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT DISTINCT
        peer_group_name

    FROM peer_groups

    ORDER BY peer_group_name
    """

    return execute_query(query)


# =============================================================================
# Company List
# =============================================================================


@st.cache_data(ttl=600)
def get_company_list():
    """
    Return company ids and names.

    Used by search boxes and dropdowns.

    Returns
    -------
    pandas.DataFrame
    """

    query = """
    SELECT
        id,
        company_name

    FROM companies

    ORDER BY company_name
    """

    return execute_query(query)


# =============================================================================
# Dashboard Snapshot by Year
# =============================================================================


@st.cache_data(ttl=600)
def get_snapshot_by_year(year):
    """
    Return latest financial dashboard snapshot for a selected year.

    Parameters
    ----------
    year : int | str

    Returns
    -------
    pandas.DataFrame
    """

    year = str(year)

    query = """
    SELECT
        fr.company_id,
        c.company_name,
        c.company_logo,
        c.about_company,
        c.website,
        c.nse_profile,
        c.bse_profile,
        c.roce_percentage,
        c.roe_percentage,

        s.broad_sector,
        s.sub_sector,

        fr.return_on_equity_pct,
        fr.net_profit_margin_pct,
        fr.debt_to_equity,
        fr.interest_coverage,
        fr.asset_turnover,
        fr.free_cash_flow_cr,
        fr.cash_from_operations_cr,
        fr.revenue_cagr_5yr,
        fr.pat_cagr_5yr,
        fr.eps_cagr_5yr,
        fr.composite_quality_score,

        mc.market_cap_crore,
        mc.enterprise_value_crore,
        mc.pe_ratio,
        mc.pb_ratio,
        mc.ev_ebitda,
        mc.dividend_yield_pct

    FROM financial_ratios fr

    LEFT JOIN companies c
        ON fr.company_id = c.id

    LEFT JOIN sectors s
        ON fr.company_id = s.company_id

    LEFT JOIN market_cap mc
        ON fr.company_id = mc.company_id

    WHERE
        substr(fr.year,-4)=?
        AND mc.year=?

    ORDER BY
        c.company_name
    """

    return execute_query(
        query,
        (
            year,
            year,
        ),
    )


# =============================================================================
# Home Dashboard KPIs
# =============================================================================


@st.cache_data(ttl=600)
def get_home_kpis(year):
    """
    Compute Home Dashboard KPI values.
    """

    df = get_snapshot_by_year(year)

    if df.empty:

        return {
            "average_roe": 0,
            "median_pe": 0,
            "median_de": 0,
            "companies": 0,
            "median_revenue_cagr": 0,
            "debt_free": 0,
        }

    return {
        "average_roe": round(
            df["return_on_equity_pct"].mean(skipna=True),
            2,
        ),
        "median_pe": round(
            df["pe_ratio"].median(skipna=True),
            2,
        ),
        "median_de": round(
            df["debt_to_equity"].median(skipna=True),
            2,
        ),
        "companies": int(df["company_id"].nunique()),
        "median_revenue_cagr": round(
            df["revenue_cagr_5yr"].median(skipna=True),
            2,
        ),
        "debt_free": int((df["debt_to_equity"] <= 0).sum()),
    }


# =============================================================================
# Sector Distribution
# =============================================================================


@st.cache_data(ttl=600)
def get_sector_breakdown(year):
    """
    Company count by broad sector.
    """

    df = get_snapshot_by_year(year)

    if df.empty:

        return pd.DataFrame()

    sector_df = (
        df.groupby(
            "broad_sector",
            dropna=False,
        )
        .size()
        .reset_index(name="companies")
        .sort_values(
            "companies",
            ascending=False,
        )
    )

    return sector_df


# =============================================================================
# Top Quality Companies
# =============================================================================


@st.cache_data(ttl=600)
def get_top_quality_companies(
    year,
    top_n=5,
):
    """
    Highest Composite Quality Score companies.
    """

    df = get_snapshot_by_year(year)

    if df.empty:

        return pd.DataFrame()

    columns = [
        "company_name",
        "broad_sector",
        "return_on_equity_pct",
        "revenue_cagr_5yr",
        "composite_quality_score",
    ]

    return (
        df[columns]
        .sort_values(
            "composite_quality_score",
            ascending=False,
        )
        .head(top_n)
        .reset_index(drop=True)
    )


# =============================================================================
# Valuation (Placeholder)
# =============================================================================


@st.cache_data(ttl=600)
def get_valuation(
    ticker,
):
    """
    Placeholder for Day 26.

    Returns an empty DataFrame until
    valuation_summary.xlsx is generated.

    Parameters
    ----------
    ticker : str

    Returns
    -------
    pandas.DataFrame
    """

    columns = [
        "company_id",
        "company_name",
        "sector",
        "pe_ratio",
        "pb_ratio",
        "ev_ebitda",
        "fcf_yield_pct",
        "sector_median_pe",
        "pe_vs_sector_median_pct",
        "flag",
    ]

    return pd.DataFrame(columns=columns)


# =============================================================================
# Dashboard Health Check
# =============================================================================


@st.cache_data(ttl=600)
def database_summary():
    """
    Return row counts for dashboard tables.

    Useful for debugging and validation.

    Returns
    -------
    pandas.DataFrame
    """

    tables = [
        "companies",
        "financial_ratios",
        "profitandloss",
        "balancesheet",
        "cashflow",
        "market_cap",
        "peer_groups",
        "peer_percentiles",
        "documents",
        "prosandcons",
        "analysis",
        "sectors",
    ]

    summary = []

    conn = get_connection()

    cursor = conn.cursor()

    for table in tables:

        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        count = cursor.fetchone()[0]

        summary.append(
            {
                "table": table,
                "rows": count,
            }
        )

    conn.close()

    return pd.DataFrame(summary)


# =============================================================================
# Dashboard Status
# =============================================================================


@st.cache_data(ttl=600)
def test_connection():
    """
    Verify dashboard database connectivity.

    Returns
    -------
    bool
    """

    try:

        conn = get_connection()

        conn.execute("SELECT 1")

        conn.close()

        return True

    except Exception:

        return False


# =============================================================================
# Company Search
# =============================================================================


@st.cache_data(ttl=600)
def search_companies():
    """
    Return all companies for the Company Profile search box.
    """

    query = """
    SELECT
        c.id,
        c.company_name,
        s.broad_sector,
        s.sub_sector
    FROM companies c

    LEFT JOIN sectors s
        ON c.id = s.company_id

    ORDER BY c.company_name
    """

    return execute_query(query)


# =============================================================================
# Company Profile
# =============================================================================


@st.cache_data(ttl=600)
def get_company_profile(company_id):
    """
    Return company profile information.
    """

    query = """
    SELECT

        c.id,
        c.company_name,
        c.company_logo,
        c.about_company,
        c.website,
        c.nse_profile,
        c.bse_profile,
        c.roce_percentage,
        c.roe_percentage,

        s.broad_sector,
        s.sub_sector

    FROM companies c

    LEFT JOIN sectors s
        ON c.id = s.company_id

    WHERE c.id = ?
    """

    df = execute_query(query, (company_id,))

    if df.empty:
        return df

    return df.iloc[0]


# =============================================================================
# Company Dashboard Data
# =============================================================================


@st.cache_data(ttl=600)
def get_company_dashboard(company_id):
    """
    Return all data required for the Company Profile dashboard.
    """

    profile = get_company_profile(company_id)

    ratios = get_ratios(company_id)

    pl = get_pl(company_id)

    pros_cons = get_pros_cons(company_id)

    market = get_market_data(company_id)

    return {
        "profile": profile,
        "ratios": ratios,
        "profit_loss": pl,
        "pros_cons": pros_cons,
        "market": market,
    }
