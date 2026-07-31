import sqlite3
import pandas as pd

conn = sqlite3.connect("nifty100.db")

tables = [
    "companies",
    "profitandloss",
    "balancesheet",
    "cashflow",
    "analysis",
    "documents",
    "prosandcons",
    "sectors",
    "stock_prices",
    "financial_ratios",
    "peer_groups",
    "market_cap"
]

results = []

for table in tables:

    count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    results.append({
        "table_name": table,
        "row_count": count
    })

    print(f"{table}: {count}")

audit_df = pd.DataFrame(results)

audit_df.to_csv(
    "output/load_audit.csv",
    index=False
)

print("\nload_audit.csv generated")

conn.close()