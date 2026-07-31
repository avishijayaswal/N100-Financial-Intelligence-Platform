import sqlite3

conn = sqlite3.connect("nifty100.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

companies = ["ABB", "TCS", "INFY"]

for company in companies:

    print("=" * 70)
    print(company)

    cursor.execute("""
        SELECT

            p.year,
            p.sales,
            p.net_profit,

            b.equity_capital,
            b.reserves,

            fr.return_on_equity_pct,
            fr.revenue_cagr_5yr

        FROM financial_ratios fr

        JOIN profitandloss p
            ON fr.company_id = p.company_id
           AND fr.year = p.year

        JOIN balancesheet b
            ON fr.company_id = b.company_id
           AND fr.year = b.year

        WHERE fr.company_id = ?

        ORDER BY p.year
    """, (company,))

    rows = cursor.fetchall()

    for row in rows:
        print(dict(row))

conn.close()