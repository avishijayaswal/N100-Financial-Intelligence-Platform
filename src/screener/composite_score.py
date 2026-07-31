"""
Composite Quality Score Engine

Day 17
-------

Calculates a sector-relative quality score (0-100)
using weighted financial metrics.

Process
-------
1. Winsorize each metric using P10/P90.
2. Scale every metric to 0-100.
3. Compute weighted category scores.
4. Compute final composite score.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# ============================================================================
# Winsorization
# ============================================================================


def winsorize_series(series: pd.Series) -> pd.Series:
    """
    Cap values between the 10th and 90th percentile.
    """

    values = series.dropna()

    if len(values) == 0:
        return series

    p10 = values.quantile(0.10)
    p90 = values.quantile(0.90)

    return series.clip(lower=p10, upper=p90)


# ============================================================================
# Scaling
# ============================================================================


def scale_to_100(
    series: pd.Series,
    reverse: bool = False,
) -> pd.Series:
    """
    Convert a numeric series into a 0–100 score.

    reverse=True is used for metrics where
    lower is better (Debt/Equity).
    """

    values = series.dropna()

    if len(values) == 0:
        return pd.Series(
            np.nan,
            index=series.index,
        )

    minimum = values.min()
    maximum = values.max()

    if minimum == maximum:
        return pd.Series(
            50,
            index=series.index,
        )

    score = ((series - minimum) / (maximum - minimum)) * 100

    if reverse:
        score = 100 - score

    return score.clip(0, 100)


# ============================================================================
# Winsorize + Scale
# ============================================================================


def normalize_metric(
    dataframe: pd.DataFrame,
    column: str,
    reverse: bool = False,
) -> pd.Series:
    """
    Winsorize and scale one metric.
    """

    winsorized = winsorize_series(dataframe[column])

    return scale_to_100(
        winsorized,
        reverse=reverse,
    )


# ============================================================================
# Sector Relative Normalization
# ============================================================================


def normalize_within_sector(
    dataframe: pd.DataFrame,
    column: str,
    reverse: bool = False,
) -> pd.Series:
    """
    Normalize one metric independently inside
    each broad sector.
    """

    output = pd.Series(
        index=dataframe.index,
        dtype=float,
    )

    for sector in dataframe["broad_sector"].dropna().unique():

        mask = dataframe["broad_sector"] == sector

        sector_values = dataframe.loc[
            mask,
            column,
        ]

        sector_values = winsorize_series(sector_values)

        output.loc[mask] = scale_to_100(
            sector_values,
            reverse=reverse,
        )

    return output


# ============================================================================
# Composite Score
# ============================================================================


def calculate_composite_quality_score(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Compute composite quality score.

    Returns
    -------
    DataFrame with score columns.
    """

    dataframe = dataframe.copy()

    # ---------------------------------------------------------
    # Profitability
    # ---------------------------------------------------------

    dataframe["roe_score"] = normalize_within_sector(
        dataframe,
        "return_on_equity_pct",
    )

    dataframe["roce_score"] = normalize_within_sector(
        dataframe,
        "roce_percentage",
    )

    dataframe["npm_score"] = normalize_within_sector(
        dataframe,
        "net_profit_margin_pct",
    )

    # ---------------------------------------------------------
    # Cash Quality
    # ---------------------------------------------------------

    dataframe["fcf_score"] = normalize_within_sector(
        dataframe,
        "free_cash_flow_cr",
    )

    dataframe["cfo_pat_score"] = normalize_within_sector(
        dataframe,
        "cfo_pat_ratio",
    )

    dataframe["fcf_positive_score"] = dataframe["fcf_positive_flag"] * 100

    # ---------------------------------------------------------
    # Growth
    # ---------------------------------------------------------

    dataframe["revenue_growth_score"] = normalize_within_sector(
        dataframe,
        "revenue_cagr_5yr",
    )

    dataframe["pat_growth_score"] = normalize_within_sector(
        dataframe,
        "pat_cagr_5yr",
    )

    # ---------------------------------------------------------
    # Leverage
    # ---------------------------------------------------------

    dataframe["de_score"] = normalize_within_sector(
        dataframe,
        "debt_to_equity",
        reverse=True,
    )

    dataframe["interest_score"] = normalize_within_sector(
        dataframe,
        "interest_coverage",
    )

    # ---------------------------------------------------------
    # Composite Score
    # ---------------------------------------------------------

    dataframe["composite_quality_score"] = (
        dataframe["roe_score"] * 0.15
        + dataframe["roce_score"] * 0.10
        + dataframe["npm_score"] * 0.10
        + dataframe["fcf_score"] * 0.15
        + dataframe["cfo_pat_score"] * 0.10
        + dataframe["fcf_positive_score"] * 0.05
        + dataframe["revenue_growth_score"] * 0.10
        + dataframe["pat_growth_score"] * 0.10
        + dataframe["de_score"] * 0.10
        + dataframe["interest_score"] * 0.05
    )

    dataframe["composite_quality_score"] = dataframe["composite_quality_score"].round(2)

    return dataframe


# ============================================================================
# Update Financial Ratios Table
# ============================================================================


def update_composite_scores(
    dataframe: pd.DataFrame,
    connection,
) -> None:
    """
    Update composite scores back into the financial_ratios table.
    """

    cursor = connection.cursor()

    rows = dataframe[
        [
            "company_id",
            "year",
            "composite_quality_score",
        ]
    ].values.tolist()

    cursor.executemany(
        """
        UPDATE financial_ratios
        SET composite_quality_score = ?
        WHERE company_id = ?
        AND year = ?
        """,
        [
            (
                score,
                company_id,
                year,
            )
            for company_id, year, score in rows
        ],
    )

    connection.commit()


# ============================================================================
# Preview
# ============================================================================


def preview_scores(
    dataframe: pd.DataFrame,
    top_n: int = 20,
) -> None:
    """
    Print highest quality companies.
    """

    columns = [
        "company_id",
        "company_name",
        "broad_sector",
        "composite_quality_score",
    ]

    print("\n========== TOP COMPOSITE SCORES ==========\n")

    print(
        dataframe.sort_values(
            "composite_quality_score",
            ascending=False,
        )[
            columns
        ].head(top_n)
    )
