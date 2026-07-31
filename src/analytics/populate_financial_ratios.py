"""
Populate the financial_ratios table.

This script computes all financial KPIs for every company-year
using the reusable analytics modules created during Sprint 2.
"""

from __future__ import annotations

import re
import sqlite3

from src.analytics.cagr import (
    calculate_eps_cagr_5yr,
    calculate_pat_cagr_5yr,
    calculate_revenue_cagr_5yr,
)
from src.analytics.cashflow_kpis import (
    calculate_capex_intensity,
    calculate_free_cash_flow,
)
from src.analytics.ratios import (
    calculate_asset_turnover,
    calculate_debt_to_equity,
    calculate_interest_coverage_ratio,
    calculate_net_profit_margin,
    calculate_operating_profit_margin,
    calculate_return_on_equity,
)

DATABASE_PATH = "nifty100.db"


def get_connection() -> sqlite3.Connection:
    """
    Create a SQLite database connection.
    """

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def clear_financial_ratios(cursor: sqlite3.Cursor) -> None:
    """
    Remove all existing KPI rows.
    """

    cursor.execute("""
        DELETE FROM financial_ratios
        """)


def extract_year(year_text: str) -> int:
    """
    Convert different year formats into sortable integers.

    Examples
    --------
    Dec 2012 -> 2012
    Mar 2015 -> 2015
    Mar-17   -> 2017
    """

    if year_text is None:
        return 0

    match = re.search(r"(20\d{2})$", str(year_text))

    if match:
        return int(match.group(1))

    match = re.search(r"-(\d{2})$", str(year_text))

    if match:
        return 2000 + int(match.group(1))

    return 0


def get_company_ids(cursor: sqlite3.Cursor) -> list[str]:
    """
    Fetch all company IDs.
    """

    cursor.execute("""
        SELECT id
        FROM companies
        ORDER BY id
        """)

    return [row["id"] for row in cursor.fetchall()]


def load_company_records(
    cursor: sqlite3.Cursor,
    company_id: str,
) -> list[sqlite3.Row]:
    """
    Load all yearly financial records for a company.

    Profit & Loss is used as the driving table.
    """

    cursor.execute(
        """
        SELECT

            p.year,

            p.sales,
            p.operating_profit,
            p.opm_percentage,
            p.other_income,
            p.interest,
            p.net_profit,
            p.eps,
            p.dividend_payout,

            b.equity_capital,
            b.reserves,
            b.borrowings,
            b.investments,
            b.total_assets,

            c.operating_activity,
            c.investing_activity,

            comp.book_value

        FROM profitandloss p

        LEFT JOIN balancesheet b
            ON p.company_id = b.company_id
           AND p.year = b.year

        LEFT JOIN cashflow c
            ON p.company_id = c.company_id
           AND p.year = c.year

        LEFT JOIN companies comp
            ON p.company_id = comp.id

        WHERE p.company_id = ?
        """,
        (company_id,),
    )

    records = cursor.fetchall()

    records.sort(key=lambda row: extract_year(row["year"]))

    # ==========================================================
    # DEBUG: Check AXISBANK raw Profit & Loss data
    # ==========================================================

    if company_id == "AXISBANK":

        print("\nAXISBANK Raw Records\n")

        for row in records[:5]:
            print(
                row["year"],
                row["sales"],
                row["operating_profit"],
                row["opm_percentage"],
            )

    return records


def build_financial_ratio_rows(
    company_id: str,
    records: list[sqlite3.Row],
) -> list[tuple]:
    """
    Compute all KPI values for one company.

    Returns:
        List of tuples ready for insertion into financial_ratios.
    """

    ratio_rows: list[tuple] = []

    for index, row in enumerate(records):

        # ==========================================================
        # Profitability KPIs
        # ==========================================================

        if row["net_profit"] is not None and row["sales"] not in (None, 0):
            net_profit_margin = calculate_net_profit_margin(
                row["net_profit"],
                row["sales"],
            )
        else:
            net_profit_margin = None

        if (
            row["operating_profit"] is not None
            and row["sales"] not in (None, 0)
            and row["opm_percentage"] is not None
        ):
            operating_profit_margin = calculate_operating_profit_margin(
                row["operating_profit"],
                row["sales"],
                row["opm_percentage"],
                company_id,
                row["year"],
            )
        else:
            operating_profit_margin = None

        if (
            row["net_profit"] is not None
            and row["equity_capital"] is not None
            and row["reserves"] is not None
        ):
            return_on_equity = calculate_return_on_equity(
                row["net_profit"],
                row["equity_capital"],
                row["reserves"],
            )
        else:
            return_on_equity = None

        # ==========================================================
        # Leverage & Efficiency KPIs
        # ==========================================================

        if (
            row["borrowings"] is not None
            and row["equity_capital"] is not None
            and row["reserves"] is not None
        ):
            debt_to_equity = calculate_debt_to_equity(
                row["borrowings"],
                row["equity_capital"],
                row["reserves"],
            )
        else:
            debt_to_equity = None

        if (
            row["operating_profit"] is not None
            and row["other_income"] is not None
            and row["interest"] is not None
        ):
            interest_coverage = calculate_interest_coverage_ratio(
                row["operating_profit"],
                row["other_income"],
                row["interest"],
            )
        else:
            interest_coverage = None

        if row["sales"] is not None and row["total_assets"] is not None:
            asset_turnover = calculate_asset_turnover(
                row["sales"],
                row["total_assets"],
            )
        else:
            asset_turnover = None

        # ==========================================================
        # Cash Flow KPIs
        # ==========================================================

        if (
            row["operating_activity"] is not None
            and row["investing_activity"] is not None
        ):
            free_cash_flow = calculate_free_cash_flow(
                row["operating_activity"],
                row["investing_activity"],
            )
        else:
            free_cash_flow = None

        if row["investing_activity"] is not None and row["sales"] not in (None, 0):
            capex_intensity, _ = calculate_capex_intensity(
                row["investing_activity"],
                row["sales"],
            )
        else:
            capex_intensity = None

        # ==========================================================
        # CAGR KPIs
        # ==========================================================

        revenue_cagr = None
        pat_cagr = None
        eps_cagr = None

        if index >= 5:

            previous = records[index - 5]

            if previous["sales"] is not None and row["sales"] is not None:
                revenue_cagr, _ = calculate_revenue_cagr_5yr(
                    previous["sales"],
                    row["sales"],
                )

            if previous["net_profit"] is not None and row["net_profit"] is not None:
                pat_cagr, _ = calculate_pat_cagr_5yr(
                    previous["net_profit"],
                    row["net_profit"],
                )

            if previous["eps"] is not None and row["eps"] is not None:
                eps_cagr, _ = calculate_eps_cagr_5yr(
                    previous["eps"],
                    row["eps"],
                )

        # ==========================================================
        # Store row
        # ==========================================================

        ratio_rows.append(
            (
                company_id,
                row["year"],
                net_profit_margin,
                operating_profit_margin,
                return_on_equity,
                debt_to_equity,
                interest_coverage,
                asset_turnover,
                free_cash_flow,
                capex_intensity,
                row["eps"],
                row["book_value"],
                row["dividend_payout"],
                row["borrowings"],
                row["operating_activity"],
                revenue_cagr,
                pat_cagr,
                eps_cagr,
                None,  # composite_quality_score
            )
        )

    return ratio_rows


def insert_ratio_rows(
    cursor: sqlite3.Cursor,
    rows: list[tuple],
) -> None:
    """
    Insert computed KPI rows into the financial_ratios table.
    """

    cursor.executemany(
        """
        INSERT INTO financial_ratios (

            company_id,
            year,

            net_profit_margin_pct,
            operating_profit_margin_pct,
            return_on_equity_pct,

            debt_to_equity,
            interest_coverage,
            asset_turnover,

            free_cash_flow_cr,
            capex_cr,

            earnings_per_share,
            book_value_per_share,
            dividend_payout_ratio_pct,

            total_debt_cr,
            cash_from_operations_cr,

            revenue_cagr_5yr,
            pat_cagr_5yr,
            eps_cagr_5yr,

            composite_quality_score

        )

        VALUES (

            ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?,
            ?, ?, ?, ?

        )
        """,
        rows,
    )


def main() -> None:
    """
    Populate the financial_ratios table.
    """

    conn = get_connection()
    cursor = conn.cursor()

    print("Connected to database.")

    # ==========================================================
    # DEBUG: Check duplicate cashflow rows
    # ==========================================================

    cursor.execute("""
    SELECT
        company_id,
        year,
        COUNT(*) AS duplicate_count
    FROM cashflow
    GROUP BY company_id, year
    HAVING COUNT(*) > 1
    """)

    duplicates = cursor.fetchall()

    print("\nDuplicate Cashflow Records:")
    for row in duplicates:
        print(dict(row))

    # ==========================================================
    # DEBUG: Show ABB duplicate cashflow rows
    # ==========================================================

    cursor.execute("""
    SELECT *
    FROM cashflow
    WHERE company_id='ABB'
    ORDER BY year,id
    """)

    for row in cursor.fetchall():
        print(dict(row))

    try:

        clear_financial_ratios(cursor)

        print("Cleared financial_ratios table.")

        company_ids = get_company_ids(cursor)

        total_rows = 0

        for company_id in company_ids:

            print(f"Processing {company_id}...")

            records = load_company_records(
                cursor,
                company_id,
            )

            if not records:
                continue

            ratio_rows = build_financial_ratio_rows(
                company_id,
                records,
            )

            insert_ratio_rows(
                cursor,
                ratio_rows,
            )

            total_rows += len(ratio_rows)

        conn.commit()

        print(f"\nInserted {total_rows} rows.")

        cursor.execute("""
        SELECT COUNT(*)
        FROM financial_ratios
        """)

        row_count = cursor.fetchone()[0]

        print(f"financial_ratios contains {row_count} rows.")

    except Exception as error:

        conn.rollback()

        print(f"\nERROR: {error}")

        raise

    finally:

        conn.close()

        print("Database connection closed.")


if __name__ == "__main__":
    main()
