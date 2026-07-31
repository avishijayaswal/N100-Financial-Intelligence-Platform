"""
Sprint 2 Day 14

Demonstrate the financial_ratios table by displaying
the latest available KPI values for five companies.
"""

import sqlite3

DATABASE_PATH = "nifty100.db"


def demo_financial_ratios():
    """Display KPI data for five companies."""

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    query = """
    SELECT
        c.company_name,
        fr.*
    FROM financial_ratios fr
    JOIN companies c
        ON fr.company_id = c.id
    WHERE fr.year = 'Mar 2024'
    ORDER BY c.company_name
    LIMIT 5;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("=" * 100)
    print("SPRINT 2 DEMO - FINANCIAL RATIOS TABLE")
    print("=" * 100)

    for row in rows:
        print(f"\nCompany : {row['company_name']}")
        print(f"Year    : {row['year']}")
        print("-" * 100)

        for column in row.keys():
            if column != "company_name":
                print(f"{column:<35} {row[column]}")

        print("=" * 100)

    conn.close()


if __name__ == "__main__":
    demo_financial_ratios()
