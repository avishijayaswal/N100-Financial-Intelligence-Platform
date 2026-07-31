"""
N100 Financial Intelligence Platform
Sprint 6 - Day 39

Reusable CRUD Layer

This module centralizes all SQLite database access for the
FastAPI REST API.

Routers should NEVER execute SQL directly.
Instead, they should call the functions defined here.

Author : N100 Financial Intelligence Platform
Sprint : 6
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pandas as pd

from src.api.database import execute_query
from src.utils.data_loader import load_latest_company_data

# ==============================================================================
# Project Paths
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

TEARSHEET_DIRECTORY = PROJECT_ROOT / "reports" / "tearsheets"

# ==============================================================================
# Internal Helpers
# ==============================================================================


def _extract_year(value: Any) -> int:
    """
    Extract a numeric year from the project's mixed year formats.

    Supported examples
    ------------------
    Mar 2014
    Dec 2012
    Mar-13
    Mar-24
    2024
    """

    if value is None:
        return -1

    text = str(value).strip()

    if text == "":
        return -1

    # ----------------------------------------------------------
    # First try 4-digit year
    # ----------------------------------------------------------

    match = re.search(r"(19|20)\d{2}", text)

    if match:
        return int(match.group())

    # ----------------------------------------------------------
    # Then try 2-digit format (Mar-13)
    # ----------------------------------------------------------

    match = re.search(r"-(\d{2})", text)

    if match:

        year = int(match.group(1))

        if year >= 90:
            return 1900 + year

        return 2000 + year

    return -1


def _prepare_year_column(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Add a helper column containing extracted numeric year.

    The original dataframe is never modified.
    """

    if dataframe.empty:
        return dataframe.copy()

    dataframe = dataframe.copy()

    dataframe["_year"] = dataframe["year"].apply(_extract_year)

    return dataframe


def _sort_by_year(
    dataframe: pd.DataFrame,
    ascending: bool = True,
) -> pd.DataFrame:
    """
    Sort dataframe chronologically.

    Works regardless of original text format.
    """

    if dataframe.empty:
        return dataframe

    dataframe = _prepare_year_column(dataframe)

    dataframe = dataframe.sort_values(
        "_year",
        ascending=ascending,
        kind="stable",
    )

    dataframe = dataframe.drop(
        columns="_year",
    )

    dataframe = dataframe.reset_index(
        drop=True,
    )

    return dataframe


def _latest_record(
    dataframe: pd.DataFrame,
) -> dict | None:
    """
    Return the newest record from a dataframe.

    Returns
    -------
    dict | None
    """

    if dataframe.empty:
        return None

    dataframe = _prepare_year_column(dataframe)

    dataframe = dataframe.sort_values(
        "_year",
        ascending=False,
        kind="stable",
    )

    dataframe = dataframe.drop(
        columns="_year",
    )

    return dataframe.iloc[0].to_dict()


def _filter_years(
    dataframe: pd.DataFrame,
    from_year: str | None = None,
    to_year: str | None = None,
) -> pd.DataFrame:
    """
    Filter rows using extracted numeric years.

    Parameters
    ----------
    from_year
        Example:
            2015
            Mar 2015
            Mar-15

    to_year
        Same accepted formats.
    """

    if dataframe.empty:
        return dataframe

    dataframe = _prepare_year_column(dataframe)

    if from_year is not None:

        start_year = _extract_year(from_year)

        dataframe = dataframe[dataframe["_year"] >= start_year]

    if to_year is not None:

        end_year = _extract_year(to_year)

        dataframe = dataframe[dataframe["_year"] <= end_year]

    dataframe = dataframe.drop(
        columns="_year",
    )

    dataframe = dataframe.reset_index(
        drop=True,
    )

    return dataframe


def _records(
    dataframe: pd.DataFrame,
) -> list[dict]:
    """
    Convert dataframe into JSON-safe list of dictionaries.
    """

    if dataframe.empty:
        return []

    records = dataframe.to_dict(orient="records")

    for record in records:

        # Compatibility alias for API tests
        if "return_on_equity_pct" in record:
            record["roe_pct"] = record["return_on_equity_pct"]

        for key, value in record.items():
            if pd.isna(value):
                record[key] = None

    return records


# ==============================================================================
# Generic Database Helpers
# ==============================================================================


def fetch_dataframe(
    query: str,
    params: tuple | None = None,
) -> pd.DataFrame:
    """
    Execute SQL and return a dataframe.

    This is the preferred helper used by
    all CRUD functions.
    """

    dataframe = execute_query(
        query=query,
        params=params,
    )

    return dataframe


def fetch_records(
    query: str,
    params: tuple | None = None,
) -> list[dict]:
    """
    Execute SQL and return list of dictionaries.
    """

    dataframe = fetch_dataframe(
        query,
        params,
    )
    # print("\nAPI TECHM:")
    # print(
    #     dataframe.loc[
    #         dataframe["id"] == "TECHM",
    #         ["id", "roe_pct"]
    #     ]
    # )
    return _records(dataframe)


def fetch_single(
    query: str,
    params: tuple | None = None,
) -> dict | None:
    """
    Execute SQL returning a single row.

    Returns None when no rows exist.
    """

    dataframe = fetch_dataframe(
        query,
        params,
    )

    if dataframe.empty:
        return None

    record = dataframe.iloc[0].to_dict()

    for key, value in record.items():
        if pd.isna(value):
            record[key] = None

    return record


# ==============================================================================
# Company Validation
# ==============================================================================


def company_exists(
    ticker: str,
) -> bool:
    """
    Check whether a company exists.
    """

    query = """
    SELECT id
    FROM companies
    WHERE UPPER(id)=UPPER(?)
    LIMIT 1
    """

    return (
        fetch_single(
            query,
            (ticker,),
        )
        is not None
    )


# ==============================================================================
# Company List
# ==============================================================================


def get_all_companies(
    sector: str | None = None,
    market_cap_category: str | None = None,
    search: str | None = None,
) -> list[dict]:
    """
    Return all companies.

    Optional Filters
    ----------------
    sector
    market_cap_category
    search
    """

    query = """
    SELECT

        c.id,

        c.company_name,

        s.broad_sector,

        s.sub_sector,

        s.market_cap_category,

        c.roe_percentage AS roe_pct,

        c.roce_percentage AS roce_pct

    FROM companies c

    LEFT JOIN sectors s

        ON c.id = s.company_id

    WHERE 1 = 1
    """

    params = []

    if sector:

        query += """
        AND LOWER(s.broad_sector)=LOWER(?)
        """

        params.append(sector)

    if market_cap_category:

        query += """
        AND LOWER(s.market_cap_category)=LOWER(?)
        """

        params.append(market_cap_category)

    if search:

        query += """
        AND (

            LOWER(c.company_name) LIKE LOWER(?)

            OR LOWER(c.id) LIKE LOWER(?)

        )
        """

        value = f"%{search}%"

        params.extend(
            [
                value,
                value,
            ]
        )

    query += """

    ORDER BY

        c.company_name ASC

    """
    return fetch_records(
        query,
        tuple(params),
    )


# ==============================================================================
# Latest Financial Ratio
# ==============================================================================


def get_latest_ratios(
    ticker: str,
) -> dict:
    """
    Return latest financial ratio row.
    """

    query = """
    SELECT *

    FROM financial_ratios

    WHERE company_id=?
    """

    dataframe = fetch_dataframe(
        query,
        (ticker,),
    )

    latest = _latest_record(
        dataframe,
    )

    if latest is None:

        return {}

    return latest


# ==============================================================================
# Latest Market Cap
# ==============================================================================


def get_latest_market_cap(
    ticker: str,
) -> dict:
    """
    Return latest valuation row.
    """

    query = """
    SELECT *

    FROM market_cap

    WHERE company_id=?
    """

    dataframe = fetch_dataframe(
        query,
        (ticker,),
    )

    latest = _latest_record(
        dataframe,
    )

    if latest is None:

        return {}

    return latest


# ==============================================================================
# Company Profile
# ==============================================================================


def get_company_profile(
    ticker: str,
) -> dict | None:
    """
    Return complete company profile.
    """

    query = """
    SELECT

        c.*,

        s.broad_sector,

        s.sub_sector,

        s.market_cap_category,

        s.index_weight_pct

    FROM companies c

    LEFT JOIN sectors s

        ON c.id=s.company_id

    WHERE UPPER(c.id)=UPPER(?)
    """

    profile = fetch_single(
        query,
        (ticker,),
    )

    if profile is None:

        return None

    profile["latest_ratios"] = get_latest_ratios(
        ticker,
    )

    profile["latest_market_cap"] = get_latest_market_cap(
        ticker,
    )

    return profile


# ==============================================================================
# Generic Financial History
# ==============================================================================


def _financial_history(
    table_name: str,
    ticker: str,
    from_year: str | None = None,
    to_year: str | None = None,
) -> list[dict]:
    """
    Shared helper for historical tables.

    Used by

    - Profit & Loss
    - Balance Sheet
    - Cash Flow
    - Ratios
    """

    query = f"""
    SELECT *

    FROM {table_name}

    WHERE company_id=?
    """

    dataframe = fetch_dataframe(
        query,
        (ticker,),
    )

    dataframe = _filter_years(
        dataframe,
        from_year,
        to_year,
    )

    dataframe = _sort_by_year(
        dataframe,
    )

    return _records(
        dataframe,
    )


# ==============================================================================
# Profit & Loss
# ==============================================================================


def get_profit_loss(
    ticker: str,
    from_year: str | None = None,
    to_year: str | None = None,
) -> list[dict]:
    """
    Return Profit & Loss history.
    """

    return _financial_history(
        table_name="profitandloss",
        ticker=ticker,
        from_year=from_year,
        to_year=to_year,
    )


# ==============================================================================
# Balance Sheet
# ==============================================================================


def get_balance_sheet(
    ticker: str,
    from_year: str | None = None,
    to_year: str | None = None,
) -> list[dict]:
    """
    Return Balance Sheet history.
    """

    return _financial_history(
        table_name="balancesheet",
        ticker=ticker,
        from_year=from_year,
        to_year=to_year,
    )


# ==============================================================================
# Cash Flow
# ==============================================================================


def get_cashflow(
    ticker: str,
    from_year: str | None = None,
    to_year: str | None = None,
) -> list[dict]:
    """
    Return Cash Flow history.
    """

    return _financial_history(
        table_name="cashflow",
        ticker=ticker,
        from_year=from_year,
        to_year=to_year,
    )


# ==============================================================================
# Financial Ratios
# ==============================================================================


def get_ratios(
    ticker: str,
    year: str | None = None,
) -> list[dict]:
    """
    Return all calculated ratios.

    Parameters
    ----------
    ticker
        Company ticker.

    year
        Optional single year filter.
    """

    dataframe = fetch_dataframe(
        """
        SELECT *
        FROM financial_ratios
        WHERE UPPER(company_id)=UPPER(?)
        """,
        (ticker,),
    )

    if dataframe.empty:
        return []

    if year is not None:

        target_year = _extract_year(year)

        dataframe = _prepare_year_column(
            dataframe,
        )

        dataframe = dataframe[dataframe["_year"] == target_year]

        dataframe = dataframe.drop(
            columns="_year",
        )

    else:

        dataframe = _sort_by_year(
            dataframe,
        )

    return _records(
        dataframe,
    )


# ==============================================================================
# Documents
# ==============================================================================


def get_documents(
    ticker: str,
) -> list[dict]:
    """
    Return annual report links.
    """

    dataframe = fetch_dataframe(
        """
        SELECT *

        FROM documents

        WHERE UPPER(company_id)=UPPER(?)

        ORDER BY Year DESC
        """,
        (ticker,),
    )

    if dataframe.empty:
        return []

    dataframe = dataframe.rename(
        columns={
            "Annual_Report": "annual_report",
            "Year": "year",
        }
    )

    return _records(
        dataframe,
    )


# ==============================================================================
# Market Cap History
# ==============================================================================


def get_market_cap_history(
    ticker: str,
) -> list[dict]:
    """
    Return historical valuation metrics.
    """

    dataframe = fetch_dataframe(
        """
        SELECT *

        FROM market_cap

        WHERE UPPER(company_id)=UPPER(?)

        ORDER BY year
        """,
        (ticker,),
    )

    return _records(
        dataframe,
    )


# ==============================================================================
# Screener
# ==============================================================================


def run_screener(
    min_roe: float | None = None,
    max_de: float | None = None,
    min_fcf: float | None = None,
    sector: str | None = None,
    min_rev_cagr_5yr: float | None = None,
    min_pat_cagr_5yr: float | None = None,
    max_pe: float | None = None,
) -> list[dict]:
    """
    Execute the company screener using optional filters.

    Returns the latest financial metrics together with
    company master information.
    """

    query = """
    SELECT

        c.id,
        c.company_name,

        s.broad_sector,
        s.sub_sector,
        s.market_cap_category,

        fr.return_on_equity_pct,
        fr.debt_to_equity,
        fr.free_cash_flow_cr,

        mc.pe_ratio,

        a.compounded_sales_growth,
        a.compounded_profit_growth

    FROM companies c

    LEFT JOIN sectors s
        ON c.id = s.company_id

    LEFT JOIN financial_ratios fr
        ON c.id = fr.company_id
    AND fr.year = (
            SELECT MAX(fr2.year)
            FROM financial_ratios fr2
            WHERE fr2.company_id = c.id
            AND fr2.year <> 'TTM'
    )

    LEFT JOIN analysis a
        ON c.id = a.company_id

    LEFT JOIN market_cap mc
        ON c.id = mc.company_id

    WHERE 1 = 1
    """

    params: list[Any] = []

    if min_roe is not None:

        query += """
        AND fr.return_on_equity_pct >= ?
        """

        params.append(min_roe)

    if max_de is not None:

        query += """
        AND fr.debt_to_equity <= ?
        """

        params.append(max_de)

    if min_fcf is not None:

        query += """
        AND fr.free_cash_flow_cr >= ?
        """

        params.append(min_fcf)

    if sector:

        query += """
        AND LOWER(s.broad_sector)=LOWER(?)
        """

        params.append(sector)

    if min_rev_cagr_5yr is not None:

        query += """
        AND a.compounded_sales_growth >= ?
        """

        params.append(min_rev_cagr_5yr)

    if min_pat_cagr_5yr is not None:

        query += """
        AND a.compounded_profit_growth >= ?
        """

        params.append(min_pat_cagr_5yr)

    if max_pe is not None:

        query += """
        AND mc.pe_ratio <= ?
        """

        params.append(max_pe)

    query += """

    ORDER BY

        fr.return_on_equity_pct DESC,
        c.company_name ASC

    """

    dataframe = fetch_dataframe(
        query,
        tuple(params),
    )
    print("\n================ BEFORE DROP_DUPLICATES ================")
    print("Rows:", len(dataframe))
    print("Unique company IDs:", dataframe["id"].nunique())

    duplicates = dataframe[dataframe.duplicated(subset="id", keep=False)]

    print("\nDuplicate companies:")
    print(
        duplicates[
            [
                "id",
                "company_name",
                "return_on_equity_pct",
            ]
        ].sort_values("id")
    )
    if dataframe.empty:
        return []

    dataframe = dataframe.drop_duplicates(
        subset="id",
        keep="first",
    )

    dataframe = dataframe.rename(
        columns={
            "return_on_equity_pct": "roe_pct",
        }
    )

    return _records(
        dataframe,
    )


# ==============================================================================
# Sector Summary
# ==============================================================================


def get_sector_summary() -> list[dict]:
    """
    Return summary statistics for every broad sector.
    """

    query = """
    SELECT

        s.broad_sector,

        COUNT(*) AS company_count,

        ROUND(
            AVG(c.roe_percentage),
            2
        ) AS median_roe,

        ROUND(
            AVG(mc.pe_ratio),
            2
        ) AS median_pe,

        ROUND(
            AVG(fr.debt_to_equity),
            2
        ) AS median_de

    FROM sectors s

    LEFT JOIN companies c
        ON s.company_id = c.id

    LEFT JOIN financial_ratios fr
        ON s.company_id = fr.company_id

    LEFT JOIN market_cap mc
        ON s.company_id = mc.company_id

    GROUP BY
        s.broad_sector

    ORDER BY
        s.broad_sector
    """

    return fetch_records(query)


# ==============================================================================
# Sector Companies
# ==============================================================================


def get_sector_companies(
    sector: str,
) -> list[dict]:
    """
    Return every company within a broad sector.
    """

    query = """
    SELECT

        c.id,
        c.company_name,

        s.broad_sector,
        s.sub_sector,

        fr.return_on_equity_pct,
        fr.debt_to_equity,
        fr.operating_profit_margin_pct,
        fr.net_profit_margin_pct,

        mc.pe_ratio,
        mc.pb_ratio

    FROM sectors s

    INNER JOIN companies c
        ON s.company_id = c.id

    LEFT JOIN financial_ratios fr
        ON s.company_id = fr.company_id

    LEFT JOIN market_cap mc
        ON s.company_id = mc.company_id

    WHERE LOWER(s.broad_sector)=LOWER(?)

    ORDER BY
        c.company_name
    """

    return fetch_records(
        query,
        (sector,),
    )


# ==============================================================================
# Peer Groups
# ==============================================================================


def peer_group_exists(
    group_name: str,
) -> bool:
    """
    Check whether a peer group exists.
    """

    query = """
    SELECT 1

    FROM peer_groups

    WHERE LOWER(peer_group_name)=LOWER(?)

    LIMIT 1
    """

    return (
        fetch_single(
            query,
            (group_name,),
        )
        is not None
    )


# ==============================================================================
# Peer Group Members
# ==============================================================================


def get_peer_group(
    group_name: str,
) -> list[dict]:
    """
    Return every company belonging to a peer group together
    with all available percentile rankings.
    """

    query = """
    SELECT

        pg.peer_group_name,

        pg.company_id,

        c.company_name,

        pg.is_benchmark,

        pp.metric,

        pp.value,

        pp.percentile_rank,

        pp.year

    FROM peer_groups pg

    INNER JOIN companies c

        ON pg.company_id = c.id

    LEFT JOIN peer_percentiles pp

        ON pg.company_id = pp.company_id

       AND pg.peer_group_name = pp.peer_group_name

    WHERE LOWER(pg.peer_group_name)=LOWER(?)

    ORDER BY

        c.company_name,

        pp.metric
    """

    dataframe = fetch_dataframe(
        query,
        (group_name,),
    )

    if dataframe.empty:
        return []

    companies: dict[str, dict] = {}

    for _, row in dataframe.iterrows():

        ticker = row["company_id"]

        if ticker not in companies:

            companies[ticker] = {
                "company_id": ticker,
                "company_name": row["company_name"],
                "peer_group": row["peer_group_name"],
                "is_benchmark": bool(row["is_benchmark"]),
                "metrics": [],
            }

        if pd.notna(row["metric"]):

            value = None if pd.isna(row["value"]) else row["value"]

            percentile_rank = (
                None if pd.isna(row["percentile_rank"]) else row["percentile_rank"]
            )

            year = None if pd.isna(row["year"]) else row["year"]

            companies[ticker]["metrics"].append(
                {
                    "metric": row["metric"],
                    "value": value,
                    "percentile_rank": percentile_rank,
                    "year": year,
                }
            )

    return list(companies.values())


# ==============================================================================
# Peer Comparison
# ==============================================================================


def get_peer_comparison(
    ticker: str,
) -> dict | None:
    """
    Return radar-chart comparison data for a company.

    Includes

    - company values
    - peer-group averages
    - benchmark company
    """

    group = fetch_single(
        """
        SELECT
            peer_group_name
        FROM peer_groups
        WHERE UPPER(company_id)=UPPER(?)
        """,
        (ticker,),
    )

    if group is None:
        return None

    peer_group = group["peer_group_name"]

    benchmark = fetch_single(
        """
        SELECT
            company_id
        FROM peer_groups
        WHERE LOWER(peer_group_name)=LOWER(?)
          AND is_benchmark=1
        LIMIT 1
        """,
        (peer_group,),
    )

    company_metrics = fetch_records(
        """
        SELECT

            metric,

            value

        FROM peer_percentiles

        WHERE UPPER(company_id)=UPPER(?)

        ORDER BY metric
        """,
        (ticker,),
    )

    peer_average = fetch_records(
        """
        SELECT

            metric,

            ROUND(
                AVG(value),
                2
            ) AS average_value

        FROM peer_percentiles

        WHERE LOWER(peer_group_name)=LOWER(?)

        GROUP BY metric

        ORDER BY metric
        """,
        (peer_group,),
    )

    benchmark_metrics = []

    if benchmark is not None:

        benchmark_metrics = fetch_records(
            """
            SELECT

                metric,

                value

            FROM peer_percentiles

            WHERE UPPER(company_id)=UPPER(?)

            ORDER BY metric
            """,
            (benchmark["company_id"],),
        )

    return {
        "company_id": ticker,
        "peer_group": peer_group,
        "benchmark_company": (benchmark["company_id"] if benchmark else None),
        "company_metrics": company_metrics,
        "peer_average": peer_average,
        "benchmark_metrics": benchmark_metrics,
    }


# ==============================================================================
# Portfolio Statistics
# ==============================================================================


def load_portfolio_statistics() -> list[dict]:
    """
    Load the pre-generated portfolio statistics CSV.

    Returns
    -------
    list[dict]
    """

    csv_path = PROJECT_ROOT / "output" / "portfolio_stats.csv"

    if not csv_path.exists():
        return []

    dataframe = pd.read_csv(
        csv_path,
    )

    return _records(
        dataframe,
    )


# ==============================================================================
# Company Documents
# ==============================================================================


def get_company_documents_with_validation(
    ticker: str,
) -> list[dict]:
    """
    Return annual reports together with a URL validation flag.

    The current implementation simply checks whether
    the value looks like a valid HTTP/HTTPS URL.

    Returns
    -------
    list[dict]
    """

    documents = get_documents(
        ticker,
    )

    for record in documents:

        url = record.get(
            "annual_report",
        )

        record["is_url_valid"] = isinstance(url, str) and url.lower().startswith(
            (
                "http://",
                "https://",
            )
        )

    return documents


# ==============================================================================
# Sector Validation
# ==============================================================================


def sector_exists(
    sector: str,
) -> bool:
    """
    Check whether a broad sector exists.
    """

    query = """
    SELECT 1

    FROM sectors

    WHERE LOWER(broad_sector)=LOWER(?)

    LIMIT 1
    """

    return (
        fetch_single(
            query,
            (sector,),
        )
        is not None
    )


# ==============================================================================
# Peer Group Lookup
# ==============================================================================


def lookup_peer_group(
    ticker: str,
) -> str | None:
    """
    Return the peer group assigned to a company.

    Returns
    -------
    str | None
    """

    row = fetch_single(
        """
        SELECT

            peer_group_name

        FROM peer_groups

        WHERE UPPER(company_id)=UPPER(?)
        """,
        (ticker,),
    )

    if row is None:
        return None

    return row["peer_group_name"]


# ==============================================================================
# Benchmark Company
# ==============================================================================


def get_peer_benchmark(
    group_name: str,
) -> str | None:
    """
    Return the benchmark company ticker
    for a peer group.

    Returns
    -------
    str | None
    """

    row = fetch_single(
        """
        SELECT

            company_id

        FROM peer_groups

        WHERE LOWER(peer_group_name)=LOWER(?)

          AND is_benchmark=1

        LIMIT 1
        """,
        (group_name,),
    )

    if row is None:
        return None

    return row["company_id"]


# ==============================================================================
# Peer Metrics
# ==============================================================================


def get_peer_metrics(
    ticker: str,
) -> list[dict]:
    """
    Return every stored peer percentile metric
    for a company.
    """

    return fetch_records(
        """
        SELECT

            metric,

            value,

            percentile_rank,

            year

        FROM peer_percentiles

        WHERE UPPER(company_id)=UPPER(?)

        ORDER BY metric
        """,
        (ticker,),
    )


# ==============================================================================
# Tearsheet Utilities
# ==============================================================================


def get_tearsheet_path(
    ticker: str,
) -> Path | None:
    """
    Return the absolute path of the company's tearsheet PDF.

    Search is case-insensitive.
    """

    ticker = ticker.upper()

    candidates = [
        TEARSHEET_DIRECTORY / f"{ticker}.pdf",
        TEARSHEET_DIRECTORY / f"{ticker.lower()}.pdf",
        TEARSHEET_DIRECTORY / f"{ticker.title()}.pdf",
    ]

    for path in candidates:

        if path.exists():
            return path

    return None


# ==============================================================================
# Latest Financial Snapshot
# ==============================================================================


def get_company_snapshot(
    ticker: str,
) -> dict:
    """
    Return a combined snapshot of the company's latest financial data.

    Combines

    - Company profile
    - Latest financial ratios
    - Latest valuation metrics
    """

    profile = get_company_profile(
        ticker,
    )

    if profile is None:
        return {}

    snapshot = profile.copy()

    latest_ratios = snapshot.pop(
        "latest_ratios",
        {},
    )

    latest_market = snapshot.pop(
        "latest_market_cap",
        {},
    )

    snapshot.update(latest_ratios)
    snapshot.update(latest_market)

    return snapshot


# ==============================================================================
# Generic Lookup Helper
# ==============================================================================


def lookup_company_name(
    ticker: str,
) -> str | None:
    """
    Return company name.

    Returns
    -------
    str | None
    """

    row = fetch_single(
        """
        SELECT company_name

        FROM companies

        WHERE UPPER(id)=UPPER(?)
        """,
        (ticker,),
    )

    if row is None:
        return None

    return row["company_name"]


# ==============================================================================
# Database Statistics
# ==============================================================================


def total_company_count() -> int:
    """
    Return number of companies.
    """

    dataframe = fetch_dataframe("""
        SELECT COUNT(*) AS total

        FROM companies
        """)

    return int(dataframe.iloc[0]["total"])


# ==============================================================================
# Validation Helpers
# ==============================================================================


def ensure_company_exists(
    ticker: str,
) -> None:
    """
    Raise ValueError when company does not exist.

    Routers may convert this to HTTP 404.
    """

    if not company_exists(
        ticker,
    ):

        raise ValueError(f"Unknown company ticker: {ticker}")


# ==============================================================================
# Module Exports
# ==============================================================================

__all__ = [
    # validation
    "company_exists",
    "ensure_company_exists",
    "sector_exists",
    "peer_group_exists",
    # company
    "get_all_companies",
    "get_company_profile",
    "get_company_snapshot",
    "lookup_company_name",
    # financial statements
    "get_profit_loss",
    "get_balance_sheet",
    "get_cashflow",
    # ratios
    "get_ratios",
    "get_latest_ratios",
    # market
    "get_latest_market_cap",
    "get_market_cap_history",
    # screener
    "run_screener",
    # sectors
    "get_sector_summary",
    "get_sector_companies",
    # peers
    "get_peer_group",
    "get_peer_comparison",
    "lookup_peer_group",
    "get_peer_benchmark",
    "get_peer_metrics",
    # portfolio
    "load_portfolio_statistics",
    # documents
    "get_documents",
    "get_company_documents_with_validation",
    # tearsheets
    "get_tearsheet_path",
    # misc
    "total_company_count",
]

# ==============================================================================
# Local Testing
# ==============================================================================

if __name__ == "__main__":
    df = load_latest_company_data()

    print("compounded_sales_growth" in df.columns)
    print("compounded_profit_growth" in df.columns)
    print("=" * 70)
    print("CRUD Layer Test")
    print("=" * 70)

    print()

    print(
        "Total Companies :",
        total_company_count(),
    )

    print()

    print(
        "Company Exists (TCS):",
        company_exists("TCS"),
    )

    print()

    print(
        "Sector Exists (IT):",
        sector_exists("IT"),
    )

    print()

    print(
        "Peer Group Exists (Private Banks):",
        peer_group_exists("Private Banks"),
    )

    print()

    profile = get_company_profile(
        "TCS",
    )

    if profile:

        print(
            "Company Name:",
            profile["company_name"],
        )

    print()

    print(
        "Screener Rows:",
        len(run_screener()),
    )

    print()

    print(
        "Sector Summary:",
        len(get_sector_summary()),
    )

    print()

    print(
        "IT Companies:",
        len(get_sector_companies("IT")),
    )

    print()

    print(
        "Peer Group Companies:",
        len(get_peer_group("Private Banks")),
    )

    print()

    comparison = get_peer_comparison("TCS")

    print(
        "Peer Comparison:",
        comparison is not None,
    )

    print()

    print(
        "Portfolio Stats:",
        len(load_portfolio_statistics()),
    )

    print()

    print(
        "Documents:",
        len(get_company_documents_with_validation("TCS")),
    )

    print()

    print("=" * 70)
    print("CRUD READY")
    print("=" * 70)
