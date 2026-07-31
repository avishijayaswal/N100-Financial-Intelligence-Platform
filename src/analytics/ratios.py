"""
Financial ratio calculation functions.

This module contains reusable functions for calculating
financial KPIs used throughout the Financial Intelligence Platform.
"""

import logging

logger = logging.getLogger(__name__)


def calculate_net_profit_margin(
    net_profit: float,
    sales: float,
) -> float | None:
    """
    Calculate Net Profit Margin.

    Formula:
        (Net Profit / Sales) * 100
    """

    if net_profit is None or sales is None:
        return None

    if sales == 0:
        return None

    return (net_profit / sales) * 100


def calculate_operating_profit_margin(
    operating_profit: float,
    sales: float,
    reported_opm: float,
    company_id: str | None = None,
    year: str | None = None,
) -> float | None:
    """
    Calculate Operating Profit Margin (OPM).

    Formula:
        (Operating Profit / Sales) * 100

    Returns:
        Operating Profit Margin as a percentage.
        Returns None if sales is zero.

    Logs:
        A warning if the calculated OPM differs from the
        reported OPM by more than 1%.
    """
    if operating_profit is None or sales is None or reported_opm is None:
        return None

    if sales == 0:
        return None

    calculated_opm = (operating_profit / sales) * 100

    if abs(calculated_opm - reported_opm) > 1:
        logger.warning(
            "OPM mismatch for company %s year %s: calculated %.2f, reported %.2f",
            company_id,
            year,
            calculated_opm,
            reported_opm,
        )

    return calculated_opm


def calculate_return_on_capital_employed(
    operating_profit: float,
    other_income: float,
    equity_capital: float,
    reserves: float,
    borrowings: float,
) -> float | None:
    """
    Calculate Return on Capital Employed (ROCE).

    Formula:
        EBIT = Operating Profit + Other Income
        ROCE = (EBIT / Capital Employed) * 100
    """

    if (
        operating_profit is None
        or other_income is None
        or equity_capital is None
        or reserves is None
        or borrowings is None
    ):
        return None

    ebit = operating_profit + other_income

    capital_employed = equity_capital + reserves + borrowings

    if capital_employed <= 0:
        return None

    return (ebit / capital_employed) * 100


def calculate_return_on_assets(
    net_profit: float,
    total_assets: float,
) -> float | None:
    """
    Calculate Return on Assets (ROA).

    Formula:
        (Net Profit / Total Assets) * 100

    Args:
        net_profit: Company's net profit.
        total_assets: Company's total assets.

    Returns:
        ROA as a percentage.
        Returns None if total assets is zero.
    """

    if net_profit is None or total_assets is None or total_assets == 0:
        return None

    roa = (net_profit / total_assets) * 100

    return round(roa, 2)


def calculate_return_on_equity(
    net_profit: float,
    equity_capital: float,
    reserves: float,
) -> float | None:
    """
    Calculate Return on Equity (ROE).

    Formula:
        (Net Profit / (Equity Capital + Reserves)) * 100

    Args:
        net_profit: Company's net profit.
        equity_capital: Share capital.
        reserves: Company's reserves and surplus.

    Returns:
        ROE as a percentage.
        Returns None if total equity is less than or equal to zero.
    """

    equity = equity_capital + reserves

    if equity <= 0:
        return None

    roe = (net_profit / equity) * 100

    return round(roe, 2)


def calculate_debt_to_equity(
    borrowings: float,
    equity_capital: float,
    reserves: float,
) -> float | None:
    """
    Calculate Debt-to-Equity Ratio.

    Formula:
        Borrowings / (Equity Capital + Reserves)

    Returns:
        0 if company has no borrowings.
        None if total equity is less than or equal to zero.
    """

    if borrowings == 0:
        return 0

    total_equity = equity_capital + reserves

    if total_equity <= 0:
        return None

    return borrowings / total_equity


def calculate_high_leverage_flag(
    debt_to_equity: float | None,
    broad_sector: str,
) -> bool:
    """
    Determine whether a company has high leverage.

    Business Rule:
        D/E > 5 and company is NOT in Financials sector.
    """

    if debt_to_equity is None:
        return False

    if broad_sector.lower() == "financials":
        return False

    return debt_to_equity > 5


def calculate_interest_coverage_ratio(
    operating_profit: float,
    other_income: float,
    interest: float,
) -> float | None:
    """
    Calculate Interest Coverage Ratio (ICR).

    Formula:
        (Operating Profit + Other Income) / Interest

    Returns:
        None if interest is zero.
    """

    if interest == 0:
        return None

    return (operating_profit + other_income) / interest


def calculate_debt_free_label(
    interest_coverage_ratio: float | None,
) -> str | None:
    """
    Return display label for debt-free companies.

    Business Rule:
        If ICR is None -> Debt Free
    """

    if interest_coverage_ratio is None:
        return "Debt Free"

    return None


def calculate_interest_coverage_warning(
    interest_coverage_ratio: float | None,
) -> bool:
    """
    Flag companies that may struggle
    to cover interest payments.

    Business Rule:
        ICR < 1.5
    """

    if interest_coverage_ratio is None:
        return False

    return interest_coverage_ratio < 1.5


def calculate_net_debt(
    borrowings: float,
    investments: float,
) -> float:
    """
    Calculate Net Debt.

    Formula:
        Borrowings - Investments
    """

    return borrowings - investments


def calculate_asset_turnover(
    sales: float,
    total_assets: float,
) -> float | None:
    """
    Calculate Asset Turnover Ratio.

    Formula:
        Sales / Total Assets

    Returns:
        None if total assets is zero.
    """

    if total_assets == 0:
        return None

    return sales / total_assets


def calculate_debt_to_equity_trend(
    previous_debt_to_equity: float,
    current_debt_to_equity: float,
) -> str:
    """
    Determine the trend in Debt-to-Equity ratio.

    Args:
        previous_debt_to_equity: Earlier year's D/E ratio.
        current_debt_to_equity: Current year's D/E ratio.

    Returns:
        Trend label:
        - Improving
        - Worsening
        - Stable
    """

    if current_debt_to_equity < previous_debt_to_equity:
        return "Improving"

    if current_debt_to_equity > previous_debt_to_equity:
        return "Worsening"

    return "Stable"
