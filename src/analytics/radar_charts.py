from __future__ import annotations

import os
import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.utils.data_loader import load_latest_company_data

# =============================================================================
# Configuration
# =============================================================================

DATABASE_PATH = "nifty100.db"

OUTPUT_FOLDER = os.path.join(
    "reports",
    "radar_charts",
)

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True,
)


# =============================================================================
# Database Connection
# =============================================================================


def get_connection() -> sqlite3.Connection:
    """
    Create SQLite connection.
    """

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    return conn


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
# Radar Metrics
# =============================================================================

RADAR_METRICS = {
    "ROE": "return_on_equity_pct",
    "ROCE": "roce_percentage",
    "Net Profit Margin": "net_profit_margin_pct",
    "Debt to Equity": "debt_to_equity",
    "Free Cash Flow": "free_cash_flow_cr",
    "PAT CAGR 5Y": "pat_cagr_5yr",
    "Revenue CAGR 5Y": "revenue_cagr_5yr",
    "Composite Score": "composite_quality_score",
}


# =============================================================================
# Prepare Dataset
# =============================================================================


def prepare_dataframe() -> pd.DataFrame:
    """
    Load latest company financials and attach peer groups.
    """

    financial_data = load_latest_company_data()

    peer_groups = load_peer_groups()

    dataframe = financial_data.merge(
        peer_groups,
        on="company_id",
        how="left",
    )

    return dataframe


# =============================================================================
# Normalize Metrics
# =============================================================================


def normalize_metrics(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Normalize every radar metric to a 0–100 scale.

    This keeps all axes comparable.
    """

    dataframe = dataframe.copy()

    for metric_name, column in RADAR_METRICS.items():

        values = dataframe[column]

        minimum = values.min(skipna=True)

        maximum = values.max(skipna=True)

        if pd.isna(minimum) or pd.isna(maximum):

            dataframe[column] = 50.0

            continue

        if maximum == minimum:

            dataframe[column] = 50.0

            continue

        normalized = ((values - minimum) / (maximum - minimum)) * 100

        dataframe[column] = normalized

    return dataframe


# =============================================================================
# Prepare Radar Values
# =============================================================================


def get_company_values(
    row: pd.Series,
) -> list:
    """
    Extract company radar values.
    """

    values = []

    for column in RADAR_METRICS.values():

        value = row[column]

        if pd.isna(value):

            value = 0

        values.append(value)

    return values


# =============================================================================
# Peer Average
# =============================================================================


def get_peer_average(
    dataframe: pd.DataFrame,
    peer_group: str,
) -> list:
    """
    Average values for one peer group.
    """

    peer_df = dataframe[dataframe["peer_group_name"] == peer_group]

    averages = []

    for column in RADAR_METRICS.values():

        averages.append(peer_df[column].mean())

    return averages


# =============================================================================
# Nifty100 Average
# =============================================================================


def get_market_average(
    dataframe: pd.DataFrame,
) -> list:
    """
    Overall Nifty100 averages.
    """

    averages = []

    for column in RADAR_METRICS.values():

        averages.append(dataframe[column].mean())

    return averages


# =============================================================================
# Radar Labels
# =============================================================================

RADAR_LABELS = list(RADAR_METRICS.keys())

# =============================================================================
# Plot Radar Chart
# =============================================================================


def plot_radar_chart(
    company_name: str,
    company_id: str,
    company_values: list,
    comparison_values: list,
    comparison_label: str,
) -> None:
    """
    Generate one radar chart and save it as PNG.
    """

    labels = RADAR_LABELS

    num_axes = len(labels)

    angles = np.linspace(
        0,
        2 * np.pi,
        num_axes,
        endpoint=False,
    ).tolist()

    # Close polygon
    company_values = company_values + [company_values[0]]
    comparison_values = comparison_values + [comparison_values[0]]
    angles += [angles[0]]

    _ = plt.figure(figsize=(8, 8))

    ax = plt.subplot(
        111,
        polar=True,
    )

    # ---------------------------------------------------------
    # Company Polygon
    # ---------------------------------------------------------

    ax.plot(
        angles,
        company_values,
        linewidth=2,
        color="tab:blue",
        label=company_name,
    )

    ax.fill(
        angles,
        company_values,
        color="tab:blue",
        alpha=0.25,
    )

    # ---------------------------------------------------------
    # Comparison Polygon
    # ---------------------------------------------------------

    ax.plot(
        angles,
        comparison_values,
        linewidth=2,
        linestyle="--",
        color="tab:orange",
        label=comparison_label,
    )

    # ---------------------------------------------------------
    # Axis Labels
    # ---------------------------------------------------------

    ax.set_xticks(angles[:-1])

    ax.set_xticklabels(
        labels,
        fontsize=9,
    )

    ax.set_ylim(
        0,
        100,
    )

    ax.set_yticks([20, 40, 60, 80, 100])

    ax.set_yticklabels(
        [
            "20",
            "40",
            "60",
            "80",
            "100",
        ],
        fontsize=8,
    )

    # ---------------------------------------------------------
    # Title
    # ---------------------------------------------------------

    plt.title(
        company_name,
        fontsize=14,
        weight="bold",
        pad=20,
    )

    plt.legend(
        loc="upper right",
        bbox_to_anchor=(1.25, 1.10),
    )

    plt.tight_layout()

    output_file = os.path.join(
        OUTPUT_FOLDER,
        f"{company_id}_radar.png",
    )

    plt.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close()


# =============================================================================
# Generate Charts
# =============================================================================


def generate_radar_charts() -> None:
    """
    Generate radar chart for every company.
    """

    dataframe = prepare_dataframe()

    dataframe = normalize_metrics(dataframe)

    total_companies = len(dataframe)

    generated = 0

    print("\n=======================================")
    print("Generating Radar Charts")
    print("=======================================\n")

    for _, row in dataframe.iterrows():

        company_id = row["company_id"]

        company_name = row["company_name"]

        peer_group = row["peer_group_name"]

        company_values = get_company_values(row)

        # -----------------------------------------------------
        # Peer Group Average
        # -----------------------------------------------------

        if pd.notna(peer_group):

            comparison_values = get_peer_average(
                dataframe,
                peer_group,
            )

            comparison_label = f"{peer_group} Average"

        # -----------------------------------------------------
        # Nifty100 Average
        # -----------------------------------------------------

        else:

            comparison_values = get_market_average(dataframe)

            comparison_label = "Nifty100 Average"

        plot_radar_chart(
            company_name=company_name,
            company_id=company_id,
            company_values=company_values,
            comparison_values=comparison_values,
            comparison_label=comparison_label,
        )

        generated += 1

        print(f"[{generated}/{total_companies}] " f"{company_name}")

    print("\n=======================================")
    print("Radar Charts Generated Successfully")
    print("=======================================")

    print(f"Charts Created : {generated}")

    print(f"Location : {OUTPUT_FOLDER}")


# =============================================================================
# Summary
# =============================================================================


def print_summary() -> None:
    """
    Print completion summary.
    """

    total_files = len(
        [file for file in os.listdir(OUTPUT_FOLDER) if file.endswith(".png")]
    )

    print("\n========================================")
    print("Radar Chart Summary")
    print("========================================")

    print(f"Output Folder : {OUTPUT_FOLDER}")
    print(f"PNG Files     : {total_files}")

    print("\nDone.")


# =============================================================================
# Main
# =============================================================================


def main():
    """
    Execute Radar Chart Engine.
    """

    print("\n========================================")
    print("N100 Radar Chart Engine")
    print("========================================")

    generate_radar_charts()

    print_summary()


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    main()
