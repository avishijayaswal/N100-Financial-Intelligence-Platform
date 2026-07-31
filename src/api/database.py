"""
N100 Financial Intelligence Platform
Sprint 6 - Day 38

FastAPI Database Utilities

This module provides reusable SQLite database access
functions for the REST API.

All API routers should use this module instead of
opening database connections directly.
"""

import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "nifty100.db"

# =============================================================================
# Database Connection
# =============================================================================


def get_connection():
    """
    Create SQLite database connection.

    Returns
    -------
    sqlite3.Connection
    """

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(f"Database not found:\n{DATABASE_PATH}")

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# =============================================================================
# Query Helpers
# =============================================================================


def execute_query(query, params=None):

    print("=" * 80)
    print("SQL QUERY")
    print(query)
    print("PARAMS:", params)

    connection = get_connection()

    try:
        dataframe = pd.read_sql_query(
            query,
            connection,
            params=params,
        )

        print("ROWS:", len(dataframe))

        return dataframe

    except Exception:
        import traceback

        traceback.print_exc()
        raise

    finally:
        connection.close()



def execute_scalar(query, params=None) -> Any | None:
    """
    Execute a query that returns a single value.

    Parameters
    ----------
    query : str

    params : tuple | None

    Returns
    -------
    Any
    """

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            query,
            params or (),
        )

        result = cursor.fetchone()

        if result is None:
            return None

        return result[0]

    finally:

        connection.close()


# =============================================================================
# Table Utilities
# =============================================================================

HEALTH_TABLES = [
    "companies",
    "profitandloss",
    "balancesheet",
    "cashflow",
    "financial_ratios",
    "sectors",
    "peer_groups",
    "peer_percentiles",
    "market_cap",
    "documents",
]


def table_exists(table_name):
    """
    Check whether a SQLite table exists.

    Parameters
    ----------
    table_name : str

    Returns
    -------
    bool
    """

    query = """
    SELECT name
    FROM sqlite_master
    WHERE type='table'
      AND name=?
    """

    return (
        execute_scalar(
            query,
            (table_name,),
        )
        is not None
    )


def get_table_row_count(table_name):
    """
    Return row count for a table.

    Parameters
    ----------
    table_name : str

    Returns
    -------
    int
    """

    if not table_exists(table_name):
        return 0

    query = f"""
    SELECT COUNT(*)
    FROM {table_name}
    """

    count = execute_scalar(query)

    if count is None:
        return 0

    return int(count)


def get_database_row_counts():
    """
    Return row counts for all core project tables.

    Returns
    -------
    dict
    """

    summary = {}

    for table in HEALTH_TABLES:

        summary[table] = get_table_row_count(table)

    return summary


# =============================================================================
# Database Health
# =============================================================================


def database_connected():
    """
    Verify database connectivity.

    Returns
    -------
    bool
    """

    try:

        connection = get_connection()

        connection.execute("SELECT 1")

        connection.close()

        return True

    except Exception:

        return False


# =============================================================================
# Demo
# =============================================================================

if __name__ == "__main__":

    print("=" * 60)
    print("N100 FastAPI Database Utility")
    print("=" * 60)

    print("\nDatabase Connected:")
    print(database_connected())

    print("\nCore Table Counts:\n")

    for table, rows in get_database_row_counts().items():

        print(f"{table:<20} {rows}")
