import sqlite3

DB_PATH = "nifty100.db"


def run_query(cursor, query, label):
    print(f"\n {label}")
    print("-" * 60)
    cursor.execute(query)
    result = cursor.fetchall()
    print(result)
    return result


def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\n STARTING DATABASE VERIFICATION")
    print("=" * 70)

    # -----------------------------
    # 1. Companies Count Check
    # -----------------------------
    cursor.execute("SELECT COUNT(*) FROM companies;")
    companies_count = cursor.fetchone()[0]
    print(f"\n Companies Count: {companies_count}")

    # -----------------------------
    # 2. Foreign Key Check
    # -----------------------------
    fk_issues = run_query(
        cursor,
        "PRAGMA foreign_key_check;",
        "Foreign Key Check"
    )

    # -----------------------------
    # 3. Sample Join Check
    # -----------------------------
    run_query(
        cursor,
        """
        SELECT c.company_name, p.year, p.sales, p.net_profit
        FROM companies c
        JOIN profitandloss p ON c.id = p.company_id
        LIMIT 10;
        """,
        "Sample Join (Companies ↔ Profit & Loss)"
    )

    # -----------------------------
    # 4. Profit & Loss NULL Check
    # -----------------------------
    run_query(
        cursor,
        """
        SELECT *
        FROM profitandloss
        WHERE sales IS NULL 
           OR net_profit IS NULL
           OR operating_profit IS NULL
        LIMIT 10;
        """,
        "NULL Check in Profit & Loss"
    )

    # -----------------------------
    # 5. Balance Sheet NULL Check
    # -----------------------------
    run_query(
        cursor,
        """
        SELECT *
        FROM balancesheet
        WHERE total_assets IS NULL 
           OR total_liabilities IS NULL
        LIMIT 10;
        """,
        "NULL Check in Balance Sheet"
    )

    # -----------------------------
    # 6. Cashflow Check
    # -----------------------------
    run_query(
        cursor,
        """
        SELECT *
        FROM cashflow
        WHERE operating_activity IS NULL 
           OR investing_activity IS NULL 
           OR financing_activity IS NULL
           OR net_cash_flow IS NULL
        LIMIT 10;
        """,
        "NULL Check in Cashflow"
    )

    # -----------------------------
    # 7. Stock Prices Check (FIXED)
    # -----------------------------
    run_query(
        cursor,
        """
        SELECT *
        FROM stock_prices
        WHERE open_price IS NULL 
           OR high_price IS NULL 
           OR low_price IS NULL 
           OR close_price IS NULL
           OR adjusted_close IS NULL
        LIMIT 10;
        """,
        "NULL Check in Stock Prices"
    )

    # -----------------------------
    # FINAL SUMMARY
    # -----------------------------
    print("\n FINAL SUMMARY")
    print("=" * 70)

    if companies_count == 92:
        print(" Companies count OK (92)")
    else:
        print(f" Companies count mismatch: {companies_count}")

    if len(fk_issues) == 0:
        print(" Foreign key integrity OK")
    else:
        print(" Foreign key issues FOUND!")

    print("\n DATABASE VERIFICATION COMPLETE")
    print("=" * 70)

    conn.close()


if __name__ == "__main__":
    main()