"""
Export Screener Results

Day 17
-------

Generates screener_output.xlsx with one sheet
per preset screener.
"""

from __future__ import annotations

import os

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

# ============================================================================
# Excel Colours
# ============================================================================

GREEN_FILL = PatternFill(
    fill_type="solid",
    start_color="C6EFCE",
)

RED_FILL = PatternFill(
    fill_type="solid",
    start_color="FFC7CE",
)


# ============================================================================
# Columns to Export
# ============================================================================

EXPORT_COLUMNS = [
    "company_id",
    "company_name",
    "broad_sector",
    "composite_quality_score",
    "return_on_equity_pct",
    "roce_percentage",
    "net_profit_margin_pct",
    "free_cash_flow_cr",
    "cfo_pat_ratio",
    "fcf_positive_flag",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "debt_to_equity",
    "interest_coverage",
    "market_cap_crore",
    "pe_ratio",
    "pb_ratio",
    "dividend_yield_pct",
    "dividend_payout",
]

# ============================================================================
# Colour Rules
# ============================================================================


def apply_colour_formatting(
    worksheet,
    dataframe,
    config,
):
    """
    Green = Pass

    Red = Fail
    """

    header = [cell.value for cell in worksheet[1]]

    for metric, threshold in config.items():

        if metric not in header:
            continue

        column = header.index(metric) + 1

        for row in range(2, worksheet.max_row + 1):

            value = worksheet.cell(
                row=row,
                column=column,
            ).value

            if value is None:
                continue

            if isinstance(threshold, (int, float)):

                if value >= threshold:

                    worksheet.cell(
                        row=row,
                        column=column,
                    ).fill = GREEN_FILL

                else:

                    worksheet.cell(
                        row=row,
                        column=column,
                    ).fill = RED_FILL


# ============================================================================
# Export Workbook
# ============================================================================


def export_screeners(
    screener_results,
    screener_config,
):
    """
    Export every screener into Excel.
    """
    print("\n========== EXPORT STARTED ==========")

    os.makedirs(
        "output",
        exist_ok=True,
    )

    output_path = "output/screener_output.xlsx"

    with pd.ExcelWriter(
        output_path,
        engine="openpyxl",
    ) as writer:

        for name, dataframe in screener_results.items():

            export_df = dataframe.copy()

            export_df = export_df.sort_values(
                "composite_quality_score",
                ascending=False,
            )

            export_df = export_df[EXPORT_COLUMNS]

            export_df.to_excel(
                writer,
                sheet_name=name[:31],
                index=False,
            )

    # ============================================================================
    # Apply Formatting
    # ============================================================================

    workbook = load_workbook(output_path)

    for sheet_name, dataframe in screener_results.items():

        worksheet = workbook[sheet_name[:31]]

        apply_colour_formatting(
            worksheet,
            dataframe,
            screener_config[sheet_name],
        )
    print("Saving workbook...")
    workbook.save(output_path)

    print(f"\nExported: {output_path}")
