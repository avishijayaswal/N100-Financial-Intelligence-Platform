import sqlite3
import traceback
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/raw")
DB_PATH = "nifty100.db"


def load_excel_to_sqlite():

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    # Load companies first so we know valid IDs
    companies_df = pd.read_excel(DATA_DIR / "companies.xlsx", header=1)

    companies_df.columns = [str(col).strip().lower() for col in companies_df.columns]

    valid_ids = set(companies_df["id"].astype(str))

    load_order = [
        "companies.xlsx",
        "sectors.xlsx",
        "profitandloss.xlsx",
        "balancesheet.xlsx",
        "cashflow.xlsx",
        "analysis.xlsx",
        "documents.xlsx",
        "prosandcons.xlsx",
        "financial_ratios.xlsx",
        "peer_groups.xlsx",
        "market_cap.xlsx",
        "stock_prices.xlsx",
    ]

    for filename in load_order:

        file = DATA_DIR / filename
        table_name = file.stem.lower()

        print("\n" + "=" * 60)
        print(f"Loading {table_name}...")

        try:

            if table_name in [
                "companies",
                "profitandloss",
                "balancesheet",
                "cashflow",
                "analysis",
                "documents",
                "prosandcons",
            ]:
                df = pd.read_excel(file, header=1)
            else:
                df = pd.read_excel(file)

            df.columns = [str(col).strip().lower() for col in df.columns]

            # Filter invalid company IDs
            if "company_id" in df.columns:

                before = len(df)

                df = df[df["company_id"].astype(str).isin(valid_ids)]

                removed = before - len(df)

                if removed > 0:
                    print(f"Removed {removed} invalid rows")

            print(f"Rows found: {len(df)}")

            df.to_sql(table_name, conn, if_exists="append", index=False)

            print(f"✓ {table_name}: {len(df)} rows loaded")

        except Exception:

            print(f"\nERROR IN TABLE: {table_name}")
            traceback.print_exc()

    conn.commit()
    conn.close()

    print("\nDatabase load complete!")


if __name__ == "__main__":
    load_excel_to_sqlite()
