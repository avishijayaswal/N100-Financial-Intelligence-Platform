"""
Sprint 2 Day 14

Preview a simple quality screener:
- ROE > 15%
- Debt-to-Equity < 1
"""

import sqlite3

DATABASE_PATH = "nifty100.db"


def run_screener():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    query = """
    SELECT
        c.company_name,
        fr.year,
        ROUND(fr.return_on_equity_pct, 2) AS roe,
        ROUND(fr.debt_to_equity, 2) AS debt_to_equity
    FROM financial_ratios fr
    JOIN companies c
        ON fr.company_id = c.id
    WHERE fr.year = 'Mar 2024'
      AND fr.return_on_equity_pct > 15
      AND fr.debt_to_equity < 1
    ORDER BY fr.return_on_equity_pct DESC;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    print("=" * 70)
    print("SPRINT 2 SCREENER PREVIEW")
    print("=" * 70)

    for company_name, year, roe, debt_to_equity in results:
        print(
            f"{company_name:30} {year:10} ROE: {roe:.2f}%   D/E: {debt_to_equity:.2f}"
        )

    print("\n" + "=" * 70)
    print(f"Companies Found: {len(results)}")
    print("=" * 70)

    conn.close()


if __name__ == "__main__":
    run_screener()
