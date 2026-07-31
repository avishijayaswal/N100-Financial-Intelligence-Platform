import sqlite3

conn = sqlite3.connect("nifty100.db")
cursor = conn.cursor()

queries = {
    "Revenue CAGR": """
        SELECT COUNT(*)
        FROM financial_ratios
        WHERE revenue_cagr_5yr IS NOT NULL
    """,
    "PAT CAGR": """
        SELECT COUNT(*)
        FROM financial_ratios
        WHERE pat_cagr_5yr IS NOT NULL
    """,
    "EPS CAGR": """
        SELECT COUNT(*)
        FROM financial_ratios
        WHERE eps_cagr_5yr IS NOT NULL
    """
}

for name, query in queries.items():
    cursor.execute(query)
    print(f"{name}: {cursor.fetchone()[0]}")



columns = [
    "net_profit_margin_pct",
    "operating_profit_margin_pct",
    "return_on_equity_pct",
    "debt_to_equity",
    "interest_coverage",
    "asset_turnover",
    "free_cash_flow_cr",
    "capex_cr",
]

print("\nKPI Population Check")
print("-" * 30)

for column in columns:
    cursor.execute(f"""
        SELECT COUNT(*)
        FROM financial_ratios
        WHERE {column} IS NOT NULL
    """)
    print(f"{column}: {cursor.fetchone()[0]}")

conn.close()