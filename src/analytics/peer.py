from __future__ import annotations

import sqlite3

import numpy as np
import pandas as pd

from src.utils.data_loader import load_latest_company_data

DATABASE_PATH = "nifty100.db"


# =============================================================================
# Database Connection
# =============================================================================


def get_connection() -> sqlite3.Connection:
    """
    Create SQLite database connection.
    """

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    return conn


# =============================================================================
# Create peer_percentiles Table
# =============================================================================


def create_peer_percentiles_table(conn: sqlite3.Connection) -> None:
    """
    Create peer_percentiles table if it does not already exist.
    """

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS peer_percentiles
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            company_id TEXT NOT NULL,

            peer_group_name TEXT NOT NULL,

            metric TEXT NOT NULL,

            value REAL,

            percentile_rank REAL,

            year TEXT
        )
        """)

    conn.commit()


# =============================================================================
# Load Peer Groups
# =============================================================================


def load_peer_groups() -> pd.DataFrame:
    """
    Load peer groups from SQLite.
    """

    conn = get_connection()

    peer_groups = pd.read_sql_query(
        """
        SELECT
            company_id,
            peer_group_name,
            is_benchmark
        FROM peer_groups
        """,
        conn,
    )

    conn.close()

    return peer_groups


# =============================================================================
# Excel / SQL Style Percent Rank
# =============================================================================


def calculate_percent_rank(
    series: pd.Series,
    inverse: bool = False,
) -> pd.Series:
    """
    Calculate Excel / SQL PERCENT_RANK.

    Highest value = 1.0
    Lowest value = 0.0

    If inverse=True,
    lower value receives higher percentile.
    """

    values = series.copy()

    valid = values.dropna()

    if len(valid) <= 1:

        result = pd.Series(
            np.nan,
            index=series.index,
        )

        result.loc[valid.index] = 1.0

        return result

    ranks = valid.rank(
        method="min",
        ascending=True,
    )

    percentiles = (ranks - 1) / (len(valid) - 1)

    if inverse:
        percentiles = 1 - percentiles

    result = pd.Series(
        np.nan,
        index=series.index,
    )

    result.loc[valid.index] = percentiles

    return result


# =============================================================================
# Metrics
# =============================================================================

METRICS = {
    "ROE": {
        "column": "return_on_equity_pct",
        "inverse": False,
    },
    "ROCE": {
        "column": "roce_percentage",
        "inverse": False,
    },
    "Net Profit Margin": {
        "column": "net_profit_margin_pct",
        "inverse": False,
    },
    "Debt to Equity": {
        "column": "debt_to_equity",
        "inverse": True,
    },
    "Free Cash Flow": {
        "column": "free_cash_flow_cr",
        "inverse": False,
    },
    "PAT CAGR 5Y": {
        "column": "pat_cagr_5yr",
        "inverse": False,
    },
    "Revenue CAGR 5Y": {
        "column": "revenue_cagr_5yr",
        "inverse": False,
    },
    "EPS CAGR 5Y": {
        "column": "eps_cagr_5yr",
        "inverse": False,
    },
    "Interest Coverage": {
        "column": "interest_coverage",
        "inverse": False,
    },
    "Asset Turnover": {
        "column": "asset_turnover",
        "inverse": False,
    },
}


# =============================================================================
# Compute Peer Percentiles
# =============================================================================


def compute_peer_percentiles() -> pd.DataFrame:
    """
    Compute percentile rankings within each peer group.
    """

    financial_data = load_latest_company_data()

    peer_groups = load_peer_groups()

    dataframe = financial_data.merge(
        peer_groups,
        on="company_id",
        how="left",
    )

    no_peer = dataframe["peer_group_name"].isna()

    if no_peer.any():

        missing = dataframe.loc[no_peer, ["company_id", "company_name"]]

    print(f"\n{len(missing)} companies have no peer group assigned.")

    results: list[dict] = []

    grouped = dataframe.dropna(subset=["peer_group_name"]).groupby("peer_group_name")

    for peer_group_name, group in grouped:

        group = group.copy()

        print(f"\nProcessing Peer Group: {peer_group_name}")

        for metric_name, metric_info in METRICS.items():

            column = metric_info["column"]

            inverse = metric_info["inverse"]

            group["percentile_rank"] = calculate_percent_rank(
                group[column],
                inverse=inverse,
            )

            for _, row in group.iterrows():

                results.append(
                    {
                        "company_id": row["company_id"],
                        "peer_group_name": peer_group_name,
                        "metric": metric_name,
                        "value": row[column],
                        "percentile_rank": row["percentile_rank"],
                        "year": row["year"],
                    }
                )

    percentile_dataframe = pd.DataFrame(results)

    return percentile_dataframe


# =============================================================================
# Save Peer Percentiles
# =============================================================================


def save_peer_percentiles(
    percentile_dataframe: pd.DataFrame,
) -> None:
    """
    Save peer percentile rankings into SQLite.
    """

    conn = get_connection()

    create_peer_percentiles_table(conn)

    cursor = conn.cursor()

    # -------------------------------------------------------------------------
    # Remove previous data
    # -------------------------------------------------------------------------

    cursor.execute("""
        DELETE FROM peer_percentiles
        """)

    conn.commit()

    # -------------------------------------------------------------------------
    # Insert fresh data
    # -------------------------------------------------------------------------

    insert_query = """
    INSERT INTO peer_percentiles
    (
        company_id,
        peer_group_name,
        metric,
        value,
        percentile_rank,
        year
    )
    VALUES
    (
        ?, ?, ?, ?, ?, ?
    )
    """

    rows = []

    for _, row in percentile_dataframe.iterrows():

        rows.append(
            (
                row["company_id"],
                row["peer_group_name"],
                row["metric"],
                None if pd.isna(row["value"]) else float(row["value"]),
                (
                    None
                    if pd.isna(row["percentile_rank"])
                    else float(row["percentile_rank"])
                ),
                row["year"],
            )
        )

    cursor.executemany(
        insert_query,
        rows,
    )

    conn.commit()

    print("\n========================================")
    print("Peer Percentiles Saved Successfully")
    print("========================================")
    print(f"Rows Inserted : {len(rows)}")

    conn.close()


# =============================================================================
# Summary
# =============================================================================


def print_summary(
    percentile_dataframe: pd.DataFrame,
) -> None:
    """
    Print summary statistics.
    """

    print("\n========================================")
    print("Peer Percentile Summary")
    print("========================================")

    print(f"Peer Groups : {percentile_dataframe['peer_group_name'].nunique()}")

    print(f"Metrics     : {percentile_dataframe['metric'].nunique()}")

    print(f"Companies   : {percentile_dataframe['company_id'].nunique()}")

    print(f"Records      : {len(percentile_dataframe)}")

    print("\nRecords per Peer Group\n")

    print(percentile_dataframe.groupby("peer_group_name").size())


# =============================================================================
# Main
# =============================================================================


def main():
    """
    Execute Peer Percentile Engine.
    """

    print("\n========================================")
    print("N100 Peer Percentile Engine")
    print("========================================")

    percentile_dataframe = compute_peer_percentiles()

    print_summary(percentile_dataframe)

    save_peer_percentiles(percentile_dataframe)

    print("\nSample Output\n")

    print(percentile_dataframe.head(20))

    print("\nDone.")


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    main()
