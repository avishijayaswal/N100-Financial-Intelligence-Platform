"""
Database Schema Inspector

N100 Financial Intelligence Platform

Utility script to inspect all SQLite tables, their columns,
sample data, and row counts.

Run:
    python check_count.py
"""

from pathlib import Path
import sqlite3
import pandas as pd


# =============================================================================
# Database Path
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent
DATABASE_PATH = PROJECT_ROOT / "nifty100.db"


# =============================================================================
# Verify Database
# =============================================================================

print("=" * 80)
print("DATABASE CHECK")
print("=" * 80)
print(f"Database Path : {DATABASE_PATH}")
print(f"Exists        : {DATABASE_PATH.exists()}")

if not DATABASE_PATH.exists():
    raise FileNotFoundError(
        f"\nDatabase not found:\n{DATABASE_PATH}"
    )


# =============================================================================
# Connect
# =============================================================================

conn = sqlite3.connect(DATABASE_PATH)


# =============================================================================
# Show Available Tables
# =============================================================================

print("\n" + "=" * 80)
print("AVAILABLE TABLES")
print("=" * 80)

tables = pd.read_sql_query(
    """
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    ORDER BY name;
    """,
    conn,
)

print(tables)

print("\nTotal Tables:", len(tables))


# =============================================================================
# Print Table Details
# =============================================================================

def print_table_info(table_name):
    """Print row count, columns and sample rows."""

    print("\n" + "=" * 80)
    print(table_name.upper())
    print("=" * 80)

    # Row Count
    count = pd.read_sql_query(
        f"SELECT COUNT(*) AS rows FROM {table_name}",
        conn,
    )

    print(f"Rows : {count.iloc[0]['rows']}")

    # Sample Data
    df = pd.read_sql_query(
        f"SELECT * FROM {table_name} LIMIT 5",
        conn,
    )

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nSample Data:")
    print(df)


# =============================================================================
# Tables to Inspect
# =============================================================================

TABLES = [
    "companies",
    "profitandloss",
    "balancesheet",
    "cashflow",
    "analysis",
    "documents",
    "prosandcons",
    "financial_ratios",
    "market_cap",
    "peer_groups",
    "peer_percentiles",
    "sectors",
    "stock_prices",
]


# =============================================================================
# Inspect Tables
# =============================================================================

for table in TABLES:
    try:
        print_table_info(table)
    except Exception as e:
        print("\n" + "=" * 80)
        print(f"ERROR : {table}")
        print("=" * 80)
        print(e)


# =============================================================================
# Close Connection
# =============================================================================

conn.close()

print("\n" + "=" * 80)
print("DATABASE INSPECTION COMPLETED")
print("=" * 80)