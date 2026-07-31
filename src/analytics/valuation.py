"""
===============================================================================
N100 Financial Intelligence Platform
Sprint 4 - Day 26
Valuation Module
===============================================================================

This module computes valuation metrics for all N100 companies.

Outputs
-------
1. valuation_summary.xlsx
2. valuation_flags.csv

Metrics
-------
• FCF Yield %
• 5-Year Median PE
• 5-Year Median PB
• 5-Year Median EV/EBITDA
• Sector Median PE
• PE vs Sector Median %
• Valuation Flags

Author:
BlueStock Internship Project
"""

from __future__ import annotations

import sqlite3

import numpy as np
import pandas as pd

from src.utils.data_loader import (
    DATABASE_PATH,
    PROJECT_ROOT,
    load_latest_company_data,
)

# =============================================================================
# Output Paths
# =============================================================================

OUTPUT_DIR = PROJECT_ROOT / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

SUMMARY_FILE = OUTPUT_DIR / "valuation_summary.xlsx"

FLAGS_FILE = OUTPUT_DIR / "valuation_flags.csv"

# =============================================================================
# Constants
# =============================================================================

CAUTION_MULTIPLIER = 1.50

DISCOUNT_MULTIPLIER = 0.70

# =============================================================================
# Database Connection
# =============================================================================


def get_connection() -> sqlite3.Connection:
    """
    Returns SQLite connection.
    """

    return sqlite3.connect(DATABASE_PATH)


# =============================================================================
# Historical Market Data
# =============================================================================


def load_market_history() -> pd.DataFrame:
    """
    Loads complete market_cap table.

    Used for historical valuation calculations.
    """

    conn = get_connection()

    query = """
    SELECT *
    FROM market_cap
    """

    dataframe = pd.read_sql_query(query, conn)

    conn.close()

    dataframe["year_number"] = (
        dataframe["year"].astype(str).str.extract(r"(\d{4})").astype(float)
    )

    dataframe = dataframe.sort_values(["company_id", "year_number"])

    return dataframe


# =============================================================================
# 5-Year Historical Median Multiples
# =============================================================================


def calculate_historical_medians(
    market_history: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculates 5-year historical valuation medians.

    Returns one row per company.
    """

    latest_year = market_history["year_number"].max()

    history = market_history[market_history["year_number"] >= latest_year - 4].copy()

    medians = (
        history.groupby("company_id")
        .agg(
            pe_5yr_median=(
                "pe_ratio",
                "median",
            ),
            pb_5yr_median=(
                "pb_ratio",
                "median",
            ),
            ev_ebitda_5yr_median=(
                "ev_ebitda",
                "median",
            ),
        )
        .reset_index()
    )

    return medians


# =============================================================================
# FCF Yield
# =============================================================================


def calculate_fcf_yield(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Computes

    FCF Yield =
    FCF / Market Cap ×100
    """

    dataframe = dataframe.copy()

    dataframe["fcf_yield_pct"] = np.where(
        dataframe["market_cap_crore"] > 0,
        (dataframe["free_cash_flow_cr"] / dataframe["market_cap_crore"]) * 100,
        np.nan,
    )

    return dataframe


# =============================================================================
# Sector Median PE
# =============================================================================


def calculate_sector_median_pe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculates latest sector median PE.
    """

    sector_pe = dataframe.groupby("broad_sector", as_index=False).agg(
        sector_median_pe=(
            "pe_ratio",
            "median",
        )
    )

    dataframe = dataframe.merge(
        sector_pe,
        on="broad_sector",
        how="left",
    )

    return dataframe


# =============================================================================
# PE Relative to Sector
# =============================================================================


def calculate_relative_pe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculates PE difference relative to sector median.
    """

    dataframe = dataframe.copy()

    dataframe["pe_vs_sector_median_pct"] = np.where(
        dataframe["sector_median_pe"] > 0,
        (
            (dataframe["pe_ratio"] - dataframe["sector_median_pe"])
            / dataframe["sector_median_pe"]
        )
        * 100,
        np.nan,
    )

    return dataframe


# =============================================================================
# Valuation Flags
# =============================================================================


def assign_valuation_flags(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Assigns valuation labels.

    Discount
    Fair
    Caution
    """

    dataframe = dataframe.copy()

    dataframe["flag"] = "Fair"

    caution_mask = (
        dataframe["pe_ratio"] > dataframe["sector_median_pe"] * CAUTION_MULTIPLIER
    )

    discount_mask = (
        dataframe["pe_ratio"] < dataframe["sector_median_pe"] * DISCOUNT_MULTIPLIER
    )

    dataframe.loc[
        caution_mask,
        "flag",
    ] = "Caution"

    dataframe.loc[
        discount_mask,
        "flag",
    ] = "Discount"

    return dataframe


# =============================================================================
# Build Valuation Summary
# =============================================================================


def build_valuation_summary() -> pd.DataFrame:
    """
    Build complete valuation summary dataframe.
    """

    print("=" * 70)
    print("Loading latest company snapshot...")
    print("=" * 70)

    latest = load_latest_company_data()

    print(f"Loaded {len(latest)} companies")

    print("\nLoading historical market valuation...")

    market_history = load_market_history()

    historical_medians = calculate_historical_medians(market_history)

    print("Historical valuation calculated.")

    # -------------------------------------------------------------------------
    # Merge historical medians
    # -------------------------------------------------------------------------

    latest = latest.merge(
        historical_medians,
        on="company_id",
        how="left",
    )

    # -------------------------------------------------------------------------
    # Compute valuation metrics
    # -------------------------------------------------------------------------

    latest = calculate_fcf_yield(latest)

    latest = calculate_sector_median_pe(latest)

    latest = calculate_relative_pe(latest)

    latest = assign_valuation_flags(latest)

    # -------------------------------------------------------------------------
    # Select final columns
    # -------------------------------------------------------------------------

    columns = [
        "company_id",
        "company_name",
        "broad_sector",
        "pe_ratio",
        "pe_5yr_median",
        "pb_ratio",
        "pb_5yr_median",
        "ev_ebitda",
        "ev_ebitda_5yr_median",
        "market_cap_crore",
        "free_cash_flow_cr",
        "fcf_yield_pct",
        "sector_median_pe",
        "pe_vs_sector_median_pct",
        "flag",
    ]

    summary = latest[columns].copy()

    summary.rename(
        columns={
            "broad_sector": "sector",
        },
        inplace=True,
    )

    summary = summary.sort_values(
        by=[
            "sector",
            "company_name",
        ]
    ).reset_index(drop=True)

    return summary


# =============================================================================
# Export Files
# =============================================================================


def export_summary(
    dataframe: pd.DataFrame,
) -> None:
    """
    Export valuation summary Excel.
    """

    dataframe.to_excel(
        SUMMARY_FILE,
        index=False,
    )

    print(f"\nSaved: {SUMMARY_FILE}")


def export_flags(
    dataframe: pd.DataFrame,
) -> None:
    """
    Export Discount/Caution companies.
    """

    flags = dataframe[
        dataframe["flag"].isin(
            [
                "Discount",
                "Caution",
            ]
        )
    ].copy()

    flags["Reason"] = np.where(
        flags["flag"] == "Discount",
        "P/E below 70% of sector median",
        "P/E above 150% of sector median",
    )

    flags.to_csv(
        FLAGS_FILE,
        index=False,
    )

    print(f"Saved: {FLAGS_FILE}")


# =============================================================================
# Summary Report
# =============================================================================


def print_summary(
    dataframe: pd.DataFrame,
) -> None:
    """
    Print execution summary.
    """

    print("\n" + "=" * 70)
    print("VALUATION MODULE SUMMARY")
    print("=" * 70)

    print(f"Companies Processed : {len(dataframe)}")

    print(f"Discount Companies : {(dataframe['flag']=='Discount').sum()}")

    print(f"Fair Companies      : {(dataframe['flag']=='Fair').sum()}")

    print(f"Caution Companies   : {(dataframe['flag']=='Caution').sum()}")

    print("=" * 70)


# =============================================================================
# Main
# =============================================================================


def main() -> None:
    """
    Main execution pipeline.
    """

    summary = build_valuation_summary()

    export_summary(summary)

    export_flags(summary)

    print_summary(summary)

    print("\nFiles generated successfully.")

    print(f"Excel : {SUMMARY_FILE}")

    print(f"CSV   : {FLAGS_FILE}")


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    main()
