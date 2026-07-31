"""
Cash Flow Intelligence Module

N100 Financial Intelligence Platform
Sprint 5 - Day 31

Generates
---------
1. output/cashflow_intelligence.xlsx
2. output/distress_alerts.csv

Features
--------
- CFO Quality Score
- CapEx Intensity
- FCF CAGR (5 Year)
- FCF Conversion %
- Distress Signal Detection
- Deleveraging Detection
- Capital Allocation Classification
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import (
    Alignment,
    Font,
    PatternFill,
)

from src.analytics.cashflow_kpis import (
    calculate_capex_intensity,
    calculate_capital_allocation_pattern,
    calculate_cfo_quality_score,
    calculate_fcf_conversion_rate,
    calculate_free_cash_flow,
)
from src.utils.data_loader import (
    load_historical_company_data,
)

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_PATH = PROJECT_ROOT / "output"

OUTPUT_FILE = OUTPUT_PATH / "cashflow_intelligence.xlsx"

DISTRESS_FILE = OUTPUT_PATH / "distress_alerts.csv"


# =============================================================================
# Excel Styling
# =============================================================================

HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="1F4E78",
)

HEADER_FONT = Font(
    bold=True,
    color="FFFFFF",
)

CENTER_ALIGNMENT = Alignment(
    horizontal="center",
    vertical="center",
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


# =============================================================================
# CAGR Helper
# =============================================================================


def calculate_fcf_cagr(
    free_cash_flow_series: pd.Series,
) -> float:
    """
    Calculate 5-Year CAGR of Free Cash Flow.

    Returns
    -------
    float
        CAGR percentage.
    """

    series = free_cash_flow_series.dropna().astype(float).reset_index(drop=True)

    if len(series) < 6:
        return np.nan

    start_value = series.iloc[-6]
    end_value = series.iloc[-1]

    if start_value <= 0 or end_value <= 0:
        return np.nan

    years = 5

    cagr = ((end_value / start_value) ** (1 / years) - 1) * 100

    return round(cagr, 2)


# =============================================================================
# Distress Signal
# =============================================================================


def calculate_distress_signal(
    latest_row: pd.Series,
) -> bool:
    """
    Distress Signal

    CFO < 0
    AND
    CFF > 0
    """

    cfo = latest_row["operating_activity"]

    cff = latest_row["financing_activity"]

    return pd.notna(cfo) and pd.notna(cff) and cfo < 0 and cff > 0


# =============================================================================
# Deleveraging Flag
# =============================================================================


def calculate_deleveraging_flag(
    company_history: pd.DataFrame,
) -> bool:
    """
    Latest year:

    Financing Activity < 0

    AND

    Borrowings decreasing YoY
    """

    if len(company_history) < 2:
        return False

    latest = company_history.iloc[-1]

    previous = company_history.iloc[-2]

    financing_negative = latest["financing_activity"] < 0

    borrowings_decreasing = latest["borrowings"] < previous["borrowings"]

    return financing_negative and borrowings_decreasing


# =============================================================================
# CFO Quality (5-Year Average)
# =============================================================================


def calculate_average_cfo_quality(
    company_history: pd.DataFrame,
):
    """
    Average CFO/PAT ratio
    over the latest five years.
    """

    latest_five = company_history.sort_values("year_number").tail(5)

    ratios = latest_five["cfo_pat_ratio"].dropna()

    if ratios.empty:
        return np.nan, "Insufficient Data"

    average_ratio = ratios.mean()

    _, label = calculate_cfo_quality_score(
        average_ratio,
        1,
    )

    return (
        round(average_ratio, 2),
        label,
    )


# =============================================================================
# Latest CapEx Intensity
# =============================================================================


def calculate_latest_capex(
    latest_row: pd.Series,
):
    """
    Calculate latest CapEx Intensity.
    """

    return calculate_capex_intensity(
        latest_row["investing_activity"],
        latest_row["sales"],
    )


# =============================================================================
# Latest FCF Conversion
# =============================================================================


def calculate_latest_fcf_conversion(
    latest_row: pd.Series,
):
    """
    Calculate latest Free Cash Flow Conversion.

    Formula:
        Free Cash Flow / Operating Profit × 100
    """

    free_cash_flow = calculate_free_cash_flow(
        latest_row["operating_activity"],
        latest_row["investing_activity"],
    )

    return calculate_fcf_conversion_rate(
        free_cash_flow,
        latest_row["operating_profit"],
    )


# =============================================================================
# Latest Capital Allocation Pattern
# =============================================================================


def calculate_latest_capital_allocation(
    latest_row: pd.Series,
    cfo_quality_score: float,
):
    """
    Determine latest capital allocation pattern.
    """

    return calculate_capital_allocation_pattern(
        latest_row["operating_activity"],
        latest_row["investing_activity"],
        latest_row["financing_activity"],
        cfo_quality_score,
    )


# =============================================================================
# Company KPI Calculation
# =============================================================================


def calculate_company_kpis(
    company_history: pd.DataFrame,
) -> dict:
    """
    Calculate all Day 31 KPIs for one company.
    """

    company_history = company_history.sort_values("year_number").copy()

    latest = company_history.iloc[-1]

    # -------------------------------------------------------------------------
    # CFO Quality
    # -------------------------------------------------------------------------

    cfo_quality_score, cfo_quality_label = calculate_average_cfo_quality(
        company_history
    )

    # -------------------------------------------------------------------------
    # CapEx
    # -------------------------------------------------------------------------

    capex_pct, capex_label = calculate_latest_capex(latest)

    # -------------------------------------------------------------------------
    # Free Cash Flow CAGR
    # -------------------------------------------------------------------------

    fcf_cagr = calculate_fcf_cagr(company_history["free_cash_flow_cr"])

    # -------------------------------------------------------------------------
    # Free Cash Flow Conversion
    # -------------------------------------------------------------------------

    fcf_conversion = calculate_latest_fcf_conversion(latest)

    # -------------------------------------------------------------------------
    # Distress
    # -------------------------------------------------------------------------

    distress_flag = calculate_distress_signal(latest)

    # -------------------------------------------------------------------------
    # Deleveraging
    # -------------------------------------------------------------------------

    deleveraging_flag = calculate_deleveraging_flag(company_history)

    # -------------------------------------------------------------------------
    # Capital Allocation
    # -------------------------------------------------------------------------

    capital_allocation = calculate_latest_capital_allocation(
        latest,
        cfo_quality_score,
    )

    return {
        "company_id": latest["company_id"],
        "company_name": latest["company_name"],
        "sector": latest["broad_sector"],
        "latest_year": latest["year"],
        "cfo_quality_score": cfo_quality_score,
        "cfo_quality_label": cfo_quality_label,
        "capex_intensity_pct": capex_pct,
        "capex_label": capex_label,
        "fcf_cagr_5yr": fcf_cagr,
        "fcf_conversion_pct": fcf_conversion,
        "distress_flag": distress_flag,
        "deleveraging_flag": deleveraging_flag,
        "capital_allocation_label": capital_allocation,
        "latest_cfo": latest["operating_activity"],
        "latest_cff": latest["financing_activity"],
        "latest_net_profit": latest["net_profit"],
    }


# =============================================================================
# Build Intelligence Table
# =============================================================================


def build_cashflow_intelligence():
    """
    Build Day 31 Cash Flow Intelligence table.
    """

    dataframe = load_historical_company_data()

    dataframe = dataframe.sort_values(
        by=[
            "company_id",
            "year_number",
        ]
    )

    records = []

    grouped = dataframe.groupby(
        "company_id",
        sort=True,
    )

    print("\nCalculating Cash Flow Intelligence...\n")

    for company_id, history in grouped:

        try:

            result = calculate_company_kpis(history)

            records.append(result)

        except Exception as error:

            print(f"{company_id} -> {error}")

    intelligence = pd.DataFrame(records)

    intelligence.sort_values(
        "company_id",
        inplace=True,
    )

    intelligence.reset_index(
        drop=True,
        inplace=True,
    )

    return intelligence


# =============================================================================
# Export Cash Flow Intelligence
# =============================================================================


def export_cashflow_intelligence(
    dataframe: pd.DataFrame,
):
    """
    Export cash flow intelligence Excel.
    """

    OUTPUT_PATH.mkdir(
        parents=True,
        exist_ok=True,
    )

    export_columns = [
        "company_id",
        "company_name",
        "sector",
        "latest_year",
        "cfo_quality_score",
        "cfo_quality_label",
        "capex_intensity_pct",
        "capex_label",
        "fcf_cagr_5yr",
        "fcf_conversion_pct",
        "distress_flag",
        "deleveraging_flag",
        "capital_allocation_label",
    ]

    dataframe = dataframe[export_columns].copy()

    dataframe.to_excel(
        OUTPUT_FILE,
        index=False,
    )

    workbook = load_workbook(OUTPUT_FILE)

    worksheet = workbook.active

    worksheet.title = "Cash Flow Intelligence"

    # -------------------------------------------------------------------------
    # Header Formatting
    # -------------------------------------------------------------------------

    for cell in worksheet[1]:

        cell.fill = HEADER_FILL

        cell.font = HEADER_FONT

        cell.alignment = CENTER_ALIGNMENT

    # -------------------------------------------------------------------------
    # Conditional Formatting
    # -------------------------------------------------------------------------

    headers = [cell.value for cell in worksheet[1]]

    label_columns = [
        "cfo_quality_label",
        "capex_label",
        "capital_allocation_label",
    ]

    for column_name in label_columns:

        column_index = headers.index(column_name) + 1

        for row in range(
            2,
            worksheet.max_row + 1,
        ):

            cell = worksheet.cell(
                row=row,
                column=column_index,
            )

            value = str(cell.value)

            if value in [
                "High Quality",
                "Asset Light",
                "Shareholder Returns",
                "Reinvestor",
            ]:

                cell.fill = GREEN_FILL

            elif value in [
                "Moderate",
                "Mixed",
            ]:

                cell.fill = YELLOW_FILL

            else:

                cell.fill = RED_FILL

    # -------------------------------------------------------------------------
    # Boolean Formatting
    # -------------------------------------------------------------------------

    boolean_columns = [
        "distress_flag",
        "deleveraging_flag",
    ]

    for column_name in boolean_columns:

        column_index = headers.index(column_name) + 1

        for row in range(
            2,
            worksheet.max_row + 1,
        ):

            cell = worksheet.cell(
                row=row,
                column=column_index,
            )
            if cell.value:

                cell.fill = RED_FILL
            else:

                cell.fill = GREEN_FILL
    # -------------------------------------------------------------------------
    # Auto Width
    # -------------------------------------------------------------------------
    for column_cells in worksheet.columns:

        length = max(
            len(str(cell.value)) if cell.value is not None else 0
            for cell in column_cells
        )

        worksheet.column_dimensions[column_cells[0].column_letter].width = min(
            length + 3,
            35,
        )
    worksheet.freeze_panes = "A2"

    workbook.save(OUTPUT_FILE)


# =============================================================================
# Export Distress Alerts
# =============================================================================


def export_distress_alerts(
    dataframe: pd.DataFrame,
):
    """
    Export only companies
    having distress signal.
    """

    distress = dataframe[dataframe["distress_flag"]].copy()

    distress = distress[
        [
            "company_id",
            "company_name",
            "sector",
            "latest_cfo",
            "latest_cff",
            "latest_net_profit",
        ]
    ]

    distress.rename(
        columns={
            "latest_cfo": "CFO",
            "latest_cff": "CFF",
            "latest_net_profit": "Latest Net Profit",
        },
        inplace=True,
    )

    distress.to_csv(
        DISTRESS_FILE,
        index=False,
    )


# =============================================================================
# Validation Summary
# =============================================================================


def print_summary(
    dataframe: pd.DataFrame,
):
    """
    Print execution summary.
    """

    print("\n" + "=" * 70)
    print("CASH FLOW INTELLIGENCE SUMMARY")
    print("=" * 70)

    print(f"Companies Processed     : {len(dataframe)}")

    print(
        "High Quality CFO        : "
        f"{(dataframe['cfo_quality_label'] == 'High Quality').sum()}"
    )

    print(
        "Moderate CFO            : "
        f"{(dataframe['cfo_quality_label'] == 'Moderate').sum()}"
    )

    print(
        "Accrual Risk            : "
        f"{(dataframe['cfo_quality_label'] == 'Accrual Risk').sum()}"
    )

    print()

    print(f"Distress Signals        : {dataframe['distress_flag'].sum()}")

    print(f"Deleveraging Companies  : {dataframe['deleveraging_flag'].sum()}")

    print()

    print(dataframe["capital_allocation_label"].value_counts())

    print("\nOutputs")

    print(f"Excel : {OUTPUT_FILE}")

    print(f"CSV   : {DISTRESS_FILE}")

    print("=" * 70)


# =============================================================================
# Main
# =============================================================================


def main():
    """
    Execute Cash Flow Intelligence pipeline.
    """

    print("\n" + "=" * 70)
    print("N100 FINANCIAL INTELLIGENCE PLATFORM")
    print("Sprint 5 - Day 31")
    print("Cash Flow Intelligence Module")
    print("=" * 70)

    dataframe = build_cashflow_intelligence()

    export_cashflow_intelligence(dataframe)

    export_distress_alerts(dataframe)

    print_summary(dataframe)

    print("\nDone.")


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":

    main()
