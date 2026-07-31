"""
Generate Capital Allocation Report.

This script reads cash flow and profit & loss data from the
SQLite database, classifies each company-year based on its
capital allocation pattern, and exports the results to:

output/capital_allocation.csv
"""

import sqlite3
from pathlib import Path

import pandas as pd

from src.analytics.cashflow_kpis import (
    calculate_capital_allocation_pattern,
    calculate_cfo_quality_score,
)

DATABASE_PATH = "nifty100.db"


def get_sign(value: float) -> str:
    """
    Return '+' for zero/positive values and '-' for negative values.
    """

    return "+" if value >= 0 else "-"


def main():
    """
    Generate capital allocation report.
    """

    conn = sqlite3.connect(DATABASE_PATH)

    query = """
    SELECT
        c.company_id,
        c.year,
        c.operating_activity,
        c.investing_activity,
        c.financing_activity,
        p.net_profit
    FROM cashflow c
    INNER JOIN profitandloss p
        ON c.company_id = p.company_id
        AND c.year = p.year
    ORDER BY
        c.company_id,
        c.year;
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    results = []

    for _, row in df.iterrows():

        cfo_score, _ = calculate_cfo_quality_score(
            row["operating_activity"],
            row["net_profit"],
        )

        pattern = calculate_capital_allocation_pattern(
            row["operating_activity"],
            row["investing_activity"],
            row["financing_activity"],
            cfo_score,
        )

        results.append(
            {
                "company_id": row["company_id"],
                "year": row["year"],
                "cfo_sign": get_sign(row["operating_activity"]),
                "cfi_sign": get_sign(row["investing_activity"]),
                "cff_sign": get_sign(row["financing_activity"]),
                "pattern_label": pattern,
            }
        )

    output_df = pd.DataFrame(results)

    output_folder = Path("output")
    output_folder.mkdir(exist_ok=True)

    output_file = output_folder / "capital_allocation.csv"

    output_df.to_csv(
        output_file,
        index=False,
    )

    print("=" * 50)
    print("Capital Allocation Report Generated Successfully")
    print(f"Rows Written : {len(output_df)}")
    print(f"Output File  : {output_file}")
    print("=" * 50)


if __name__ == "__main__":
    main()
