"""
N100 Financial Intelligence Platform
Sprint 5 - Day 29

Analysis Text Parser

This module parses CAGR and ROE text from the analysis table
into a structured format suitable for downstream analytics.

Outputs
-------
output/analysis_parsed.csv
output/parse_failures.csv
output/cross_validation_report.csv
"""

import re
import sqlite3
from pathlib import Path

import pandas as pd

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "output"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# =============================================================================
# Regex Pattern
# =============================================================================

# Matches examples such as:
#
# "10 Years: 21%"
# "5 Years: 22%"
# "3 Years : 17.5%"
# "1 Year: 8%"
#
# Groups:
#   1 -> Period
#   2 -> Percentage Value
#

PATTERN = re.compile(
    r"(\d+)\s*Years?\s*:?\s*([\d.]+)%",
    flags=re.IGNORECASE,
)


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
# Load Analysis Table
# =============================================================================


def load_analysis():
    """
    Load analysis table.

    Returns
    -------
    pandas.DataFrame
    """

    conn = get_connection()

    try:

        dataframe = pd.read_sql_query(
            """
            SELECT
                company_id,
                compounded_sales_growth,
                compounded_profit_growth,
                stock_price_cagr,
                roe
            FROM analysis
            """,
            conn,
        )

    finally:

        conn.close()

    return dataframe


# =============================================================================
# Load Financial Ratios
# =============================================================================


def load_financial_ratios():
    """
    Load financial ratios table.

    Returns
    -------
    pandas.DataFrame
    """

    conn = get_connection()

    try:

        dataframe = pd.read_sql_query(
            """
            SELECT
                company_id,
                year,
                revenue_cagr_5yr,
                pat_cagr_5yr,
                eps_cagr_5yr
            FROM financial_ratios
            """,
            conn,
        )

    finally:

        conn.close()

    return dataframe


# =============================================================================
# Parse Single Text Value
# =============================================================================


def parse_text(
    text,
):
    """
    Parse CAGR / ROE text.

    Parameters
    ----------
    text : str

    Returns
    -------
    tuple

        (period_years, value_pct)

    Returns (None, None) if parsing fails.
    """

    if pd.isna(text):

        return None, None

    text = str(text).strip()

    match = PATTERN.search(text)

    if match is None:

        return None, None

    period = int(match.group(1))

    value = float(match.group(2))

    return period, value


# =============================================================================
# Parse Metric
# =============================================================================


def parse_metric(
    company_id,
    metric_name,
    text,
):
    """
    Parse one metric entry.

    Parameters
    ----------
    company_id : str

    metric_name : str

    text : str

    Returns
    -------
    dict | None
    """

    period, value = parse_text(text)

    if period is None:

        return None

    return {
        "company_id": company_id,
        "metric_type": metric_name,
        "period_years": period,
        "value_pct": value,
    }


# =============================================================================
# Parse Entire Analysis Table
# =============================================================================


def parse_analysis_table():
    """
    Parse all CAGR and ROE text from the analysis table.

    Returns
    -------
    tuple[pandas.DataFrame, pandas.DataFrame]

        Parsed dataframe
        Failed parse dataframe
    """

    analysis = load_analysis()

    parsed_rows = []

    failed_rows = []

    metric_columns = {
        "compounded_sales_growth": "Revenue CAGR",
        "compounded_profit_growth": "PAT CAGR",
        "stock_price_cagr": "Stock Price CAGR",
        "roe": "ROE",
    }

    for _, row in analysis.iterrows():

        company_id = row["company_id"]

        for column_name, metric_name in metric_columns.items():

            text = row[column_name]

            parsed = parse_metric(
                company_id=company_id,
                metric_name=metric_name,
                text=text,
            )

            if parsed is None:

                failed_rows.append(
                    {
                        "company_id": company_id,
                        "metric_type": metric_name,
                        "original_text": text,
                    }
                )

                continue

            parsed_rows.append(parsed)

    parsed_df = pd.DataFrame(parsed_rows)

    failed_df = pd.DataFrame(failed_rows)

    return parsed_df, failed_df


# =============================================================================
# Save Parsed Outputs
# =============================================================================


def save_parsed_outputs(
    parsed_df,
    failed_df,
):
    """
    Save parser outputs.

    Parameters
    ----------
    parsed_df : pandas.DataFrame

    failed_df : pandas.DataFrame
    """

    parsed_path = OUTPUT_DIR / "analysis_parsed.csv"

    failures_path = OUTPUT_DIR / "parse_failures.csv"

    parsed_df.to_csv(
        parsed_path,
        index=False,
    )

    failed_df.to_csv(
        failures_path,
        index=False,
    )

    print()

    print("=" * 70)

    print("Analysis parsing completed.")

    print(f"Parsed records : {len(parsed_df)}")

    print(f"Failed records : {len(failed_df)}")

    print()

    print(f"Saved : {parsed_path}")

    print(f"Saved : {failures_path}")

    print("=" * 70)


# =============================================================================
# Cross Validation
# =============================================================================


def cross_validate(
    parsed_df,
):
    """
    Cross-validate parsed values against the Financial Ratio Engine.

    Only metrics currently available in financial_ratios are validated.

    Returns
    -------
    pandas.DataFrame
    """

    ratios = load_financial_ratios()

    # -------------------------------------------------------------------------
    # Keep latest annual record for every company
    # -------------------------------------------------------------------------

    ratios = ratios.copy()

    ratios = ratios[ratios["year"] != "TTM"]

    ratios["year_number"] = (
        ratios["year"].astype(str).str.extract(r"(\d{4})").astype(float)
    )

    ratios = ratios.sort_values(
        by=[
            "company_id",
            "year_number",
        ]
    )

    ratios = ratios.drop_duplicates(
        subset="company_id",
        keep="last",
    )

    ratios.drop(
        columns="year_number",
        inplace=True,
    )

    # -------------------------------------------------------------------------
    # Validation
    # -------------------------------------------------------------------------

    validation_rows = []

    metric_lookup = {
        "Revenue CAGR": "revenue_cagr_5yr",
        "PAT CAGR": "pat_cagr_5yr",
    }

    for _, parsed in parsed_df.iterrows():

        company = parsed["company_id"]

        metric = parsed["metric_type"]

        period = parsed["period_years"]

        parsed_value = parsed["value_pct"]

        # -------------------------------------------------------------
        # Only 5-year Revenue/PAT exist in database
        # -------------------------------------------------------------

        if period != 5:

            validation_rows.append(
                {
                    "company_id": company,
                    "metric_type": metric,
                    "period_years": period,
                    "parsed_value": parsed_value,
                    "computed_value": None,
                    "difference_pct": None,
                    "status": "SKIPPED",
                    "reason": "No matching KPI stored in financial_ratios",
                }
            )

            continue

        if metric not in metric_lookup:

            validation_rows.append(
                {
                    "company_id": company,
                    "metric_type": metric,
                    "period_years": period,
                    "parsed_value": parsed_value,
                    "computed_value": None,
                    "difference_pct": None,
                    "status": "SKIPPED",
                    "reason": "Metric not available for validation",
                }
            )

            continue

        ratio_row = ratios[ratios["company_id"] == company]

        if ratio_row.empty:

            validation_rows.append(
                {
                    "company_id": company,
                    "metric_type": metric,
                    "period_years": period,
                    "parsed_value": parsed_value,
                    "computed_value": None,
                    "difference_pct": None,
                    "status": "NO_DATA",
                    "reason": "Company not found",
                }
            )

            continue

        column = metric_lookup[metric]

        computed_value = ratio_row.iloc[0][column]

        if pd.isna(computed_value):

            validation_rows.append(
                {
                    "company_id": company,
                    "metric_type": metric,
                    "period_years": period,
                    "parsed_value": parsed_value,
                    "computed_value": None,
                    "difference_pct": None,
                    "status": "NO_DATA",
                    "reason": "Computed KPI missing",
                }
            )

            continue

        difference = abs(parsed_value - computed_value)

        status = "PASS"

        if difference > 5:

            status = "REVIEW"

        validation_rows.append(
            {
                "company_id": company,
                "metric_type": metric,
                "period_years": period,
                "parsed_value": round(parsed_value, 2),
                "computed_value": round(computed_value, 2),
                "difference_pct": round(difference, 2),
                "status": status,
                "reason": "",
            }
        )

    validation_df = pd.DataFrame(validation_rows)

    validation_path = OUTPUT_DIR / "cross_validation_report.csv"

    validation_df.to_csv(
        validation_path,
        index=False,
    )

    print(f"Saved : {validation_path}")

    return validation_df


# =============================================================================
# Main
# =============================================================================


def main():
    """
    Execute the complete NLP parsing pipeline.
    """

    print("\n" + "=" * 70)
    print("N100 Financial Intelligence Platform")
    print("Sprint 5 - Day 29")
    print("Analysis Text Parser")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # Parse Analysis Table
    # -------------------------------------------------------------------------

    parsed_df, failed_df = parse_analysis_table()

    save_parsed_outputs(
        parsed_df,
        failed_df,
    )

    # -------------------------------------------------------------------------
    # Cross Validation
    # -------------------------------------------------------------------------

    validation_df = cross_validate(
        parsed_df,
    )

    print()

    print("=" * 70)
    print("Summary")
    print("=" * 70)

    print(f"Parsed Records      : {len(parsed_df)}")
    print(f"Failed Parses       : {len(failed_df)}")
    print(f"Validation Records  : {len(validation_df)}")

    if not validation_df.empty:

        print(
            "Review Required     :",
            (validation_df["status"] == "REVIEW").sum(),
        )

        print(
            "Passed Validation   :",
            (validation_df["status"] == "PASS").sum(),
        )

        print(
            "Skipped Validation  :",
            (validation_df["status"] == "SKIPPED").sum(),
        )

        print(
            "Missing KPI Data    :",
            (validation_df["status"] == "NO_DATA").sum(),
        )

    print("=" * 70)
    print("Parser completed successfully.")
    print("=" * 70)


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":

    main()
