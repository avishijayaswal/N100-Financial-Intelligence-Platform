"""
Peer Comparison Excel Report

N100 Financial Intelligence Platform
Sprint 3 - Day 20

Generates:
output/peer_comparison.xlsx

Features
--------
- One worksheet per peer group
- Company KPIs
- Peer percentile rankings
- Conditional formatting
- Benchmark highlighting
- Median summary row
"""

import sqlite3
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import (
    Alignment,
    Font,
    PatternFill,
)
from openpyxl.utils import get_column_letter

from src.analytics.peer import load_peer_groups
from src.utils.data_loader import load_latest_company_data

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "nifty100.db"

OUTPUT_PATH = PROJECT_ROOT / "output"

OUTPUT_FILE = OUTPUT_PATH / "peer_comparison.xlsx"


# =============================================================================
# Database Connection
# =============================================================================


def get_connection():
    """
    Create SQLite connection.
    """

    return sqlite3.connect(DATABASE_PATH)


# =============================================================================
# Workbook Styles
# =============================================================================

HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="1F4E78",
)

HEADER_FONT = Font(
    bold=True,
    color="FFFFFF",
)

GREEN_FILL = PatternFill(
    fill_type="solid",
    fgColor="C6EFCE",
)

YELLOW_FILL = PatternFill(
    fill_type="solid",
    fgColor="FFF2CC",
)

RED_FILL = PatternFill(
    fill_type="solid",
    fgColor="F4CCCC",
)

BENCHMARK_FILL = PatternFill(
    fill_type="solid",
    fgColor="FFD966",
)

SUMMARY_FILL = PatternFill(
    fill_type="solid",
    fgColor="D9EAD3",
)


# =============================================================================
# KPI Columns
# =============================================================================

KPI_COLUMNS = [
    "return_on_equity_pct",
    "roce_percentage",
    "net_profit_margin_pct",
    "operating_profit_margin_pct",
    "debt_to_equity",
    "interest_coverage",
    "asset_turnover",
    "free_cash_flow_cr",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "eps_cagr_5yr",
    "cash_from_operations_cr",
    "cfo_pat_ratio",
    "market_cap_crore",
    "pe_ratio",
    "pb_ratio",
    "dividend_yield_pct",
    "sales",
    "net_profit",
    "composite_quality_score",
]


# =============================================================================
# Percentile Metrics
# =============================================================================

PERCENTILE_METRICS = {
    "ROE": "ROE Percentile",
    "ROCE": "ROCE Percentile",
    "Net Profit Margin": "Net Profit Margin Percentile",
    "Debt to Equity": "Debt to Equity Percentile",
    "Free Cash Flow": "Free Cash Flow Percentile",
    "PAT CAGR 5Y": "PAT CAGR 5Y Percentile",
    "Revenue CAGR 5Y": "Revenue CAGR 5Y Percentile",
    "EPS CAGR 5Y": "EPS CAGR 5Y Percentile",
    "Interest Coverage": "Interest Coverage Percentile",
    "Asset Turnover": "Asset Turnover Percentile",
}


# =============================================================================
# Load Percentile Table
# =============================================================================


def load_percentiles():
    """
    Load peer percentile rankings from SQLite.
    """

    conn = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            company_id,
            metric,
            percentile_rank
        FROM peer_percentiles
        """,
        conn,
    )

    conn.close()

    return dataframe


# =============================================================================
# Prepare Report Data
# =============================================================================


def prepare_peer_report():
    """
    Merge all data required for the report.
    """

    financial_data = load_latest_company_data()

    peer_groups = load_peer_groups()

    percentiles = load_percentiles()

    # -------------------------------------------------------------------------
    # Pivot percentile table
    # -------------------------------------------------------------------------

    percentiles = percentiles.pivot(
        index="company_id",
        columns="metric",
        values="percentile_rank",
    ).reset_index()

    percentiles.rename(
        columns=PERCENTILE_METRICS,
        inplace=True,
    )

    # -------------------------------------------------------------------------
    # Merge Peer Groups
    # -------------------------------------------------------------------------

    dataframe = financial_data.merge(
        peer_groups,
        on="company_id",
        how="inner",
    )

    # -------------------------------------------------------------------------
    # Merge Percentiles
    # -------------------------------------------------------------------------

    dataframe = dataframe.merge(
        percentiles,
        on="company_id",
        how="left",
    )

    dataframe.sort_values(
        by=[
            "peer_group_name",
            "company_name",
        ],
        inplace=True,
    )

    dataframe.reset_index(
        drop=True,
        inplace=True,
    )

    return dataframe


# =============================================================================
# Formatting Helpers
# =============================================================================


def apply_header_style(worksheet):
    """
    Format worksheet header.
    """

    for cell in worksheet[1]:

        cell.fill = HEADER_FILL

        cell.font = HEADER_FONT

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
        )


def autosize_columns(worksheet):
    """
    Automatically resize worksheet columns.
    """

    for column in worksheet.columns:

        length = 0

        column_letter = get_column_letter(column[0].column)

        for cell in column:

            try:

                length = max(
                    length,
                    len(str(cell.value)),
                )

            except Exception:

                pass

        worksheet.column_dimensions[column_letter].width = min(length + 3, 35)


def freeze_header(worksheet):
    """
    Freeze first row.
    """

    worksheet.freeze_panes = "A2"


# =============================================================================
# Percentile Coloring
# =============================================================================


def apply_percentile_colors(worksheet, percentile_columns):
    """
    Apply color coding to percentile rank columns.
    """

    header_row = 1
    data_start_row = 2

    for column_name in percentile_columns:

        column_index = None

        for cell in worksheet[header_row]:

            if cell.value == column_name:

                column_index = cell.column

                break

        if column_index is None:

            continue

        for row in range(
            data_start_row,
            worksheet.max_row + 1,
        ):

            cell = worksheet.cell(
                row=row,
                column=column_index,
            )

            value = cell.value

            if value is None:

                continue

            try:

                numeric_value = float(value)

            except Exception:

                continue

            if numeric_value >= 0.75:

                cell.fill = GREEN_FILL

            elif numeric_value <= 0.25:

                cell.fill = RED_FILL

            else:

                cell.fill = YELLOW_FILL

            cell.number_format = "0%"


# =============================================================================
# Benchmark Highlighting
# =============================================================================


def highlight_benchmark_row(worksheet, dataframe):
    """
    Highlight benchmark company row.
    """

    benchmark_rows = dataframe[dataframe["is_benchmark"] == 1]

    if benchmark_rows.empty:

        return

    benchmark_company = benchmark_rows.iloc[0]["company_id"]

    company_id_column = 1

    for row in range(2, worksheet.max_row + 1):

        if worksheet.cell(row, company_id_column).value == benchmark_company:

            for cell in worksheet[row]:

                cell.fill = BENCHMARK_FILL

                cell.font = Font(bold=True)

            break


# =============================================================================
# Summary Row
# =============================================================================


def add_summary_row(worksheet, dataframe):
    """
    Add peer group median summary row.
    """

    summary_row = worksheet.max_row + 1

    worksheet.cell(
        summary_row,
        1,
        value="Median",
    )

    worksheet.cell(
        summary_row,
        1,
    ).font = Font(bold=True)

    for column_index in range(
        1,
        worksheet.max_column + 1,
    ):

        cell = worksheet.cell(
            summary_row,
            column_index,
        )

        cell.fill = SUMMARY_FILL

        cell.font = Font(bold=True)

    columns = [cell.value for cell in worksheet[1]]

    for column_name in columns:

        if column_name in [
            "company_id",
            "company_name",
            "peer_group_name",
            "is_benchmark",
        ]:

            continue

        if column_name not in dataframe.columns:

            continue

        if not pd.api.types.is_numeric_dtype(dataframe[column_name]):

            continue

        median_value = dataframe[column_name].median()

        column_position = columns.index(column_name) + 1

        worksheet.cell(
            summary_row,
            column_position,
            value=median_value,
        )


# =============================================================================
# Create Peer Group Sheet
# =============================================================================


def create_peer_group_sheet(
    workbook,
    peer_group_name,
    group_dataframe,
):
    """
    Create one worksheet for a peer group.
    """

    sheet_name = peer_group_name[:31]

    worksheet = workbook.create_sheet(title=sheet_name)

    display_columns = (
        [
            "company_id",
            "company_name",
        ]
        + KPI_COLUMNS
        + list(PERCENTILE_METRICS.values())
    )

    available_columns = [
        column for column in display_columns if column in group_dataframe.columns
    ]

    report_dataframe = group_dataframe[available_columns].copy()

    worksheet.append(report_dataframe.columns.tolist())

    for row in report_dataframe.itertuples(index=False):

        worksheet.append(list(row))

    apply_header_style(worksheet)

    freeze_header(worksheet)

    autosize_columns(worksheet)

    apply_percentile_colors(
        worksheet,
        list(PERCENTILE_METRICS.values()),
    )

    highlight_benchmark_row(
        worksheet,
        group_dataframe,
    )

    add_summary_row(
        worksheet,
        report_dataframe,
    )


# =============================================================================
# Export Workbook
# =============================================================================


def export_peer_comparison():
    """
    Generate peer_comparison.xlsx workbook.
    """

    OUTPUT_PATH.mkdir(exist_ok=True)

    dataframe = prepare_peer_report()

    workbook = Workbook()

    default_sheet = workbook.active

    workbook.remove(default_sheet)

    peer_groups = sorted(dataframe["peer_group_name"].dropna().unique())

    for peer_group_name in peer_groups:

        group_dataframe = dataframe[
            dataframe["peer_group_name"] == peer_group_name
        ].copy()

        create_peer_group_sheet(
            workbook,
            peer_group_name,
            group_dataframe,
        )

    workbook.save(OUTPUT_FILE)

    print("\n========================================")
    print("Peer Comparison Excel Report Generated")
    print("========================================")
    print(f"Output File : {OUTPUT_FILE}")
    print(f"Peer Groups : {len(peer_groups)}")
    print(f"Worksheets  : {len(workbook.sheetnames)}")
    print("========================================")


# =============================================================================
# Main
# =============================================================================


def main():
    """
    Execute Day 20 peer comparison export.
    """

    print("\n========================================")
    print("N100 Peer Comparison Report")
    print("Sprint 3 - Day 20")
    print("========================================")

    export_peer_comparison()

    print("\nDone.")


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    main()
