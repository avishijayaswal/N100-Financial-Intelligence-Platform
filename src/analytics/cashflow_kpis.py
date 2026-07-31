"""
Cash flow KPI calculation functions.

This module contains reusable functions for calculating
cash flow metrics used throughout the Financial Intelligence Platform.
"""



def calculate_free_cash_flow(
    operating_activity: float,
    investing_activity: float,
) -> float:
    """
    Calculate Free Cash Flow (FCF).

    Formula:
        Operating Activity + Investing Activity

    Note:
        Investing activity is usually negative because
        companies spend money on assets.

    Returns:
        Free Cash Flow.
        Negative values are allowed.
    """

    return operating_activity + investing_activity


def calculate_cfo_quality_score(
    total_cfo: float,
    total_pat: float,
) -> tuple[float | None, str | None]:
    """
    Calculate CFO Quality Score.

    Formula:
        CFO / PAT

    Classification:
        > 1.0  -> High Quality
        0.5-1.0 -> Moderate
        < 0.5 -> Accrual Risk

    Returns:
        (score, classification)

        Returns (None, None) if PAT is zero.
    """

    if total_pat == 0:
        return None, None

    score = total_cfo / total_pat

    if score > 1.0:
        label = "High Quality"

    elif score >= 0.5:
        label = "Moderate"

    else:
        label = "Accrual Risk"

    return score, label


def calculate_capex_intensity(
    investing_activity: float,
    sales: float,
) -> tuple[float | None, str | None]:
    """
    Calculate CapEx Intensity.

    Formula:
        abs(Investing Activity) / Sales * 100

    Classification:
        <3%  -> Asset Light
        3-8% -> Moderate
        >8%  -> Capital Intensive

    Returns:
        (capex_percentage, classification)

        Returns (None, None) if sales is zero.
    """

    if sales == 0:
        return None, None

    intensity = (abs(investing_activity) / sales) * 100

    if intensity < 3:
        label = "Asset Light"

    elif intensity <= 8:
        label = "Moderate"

    else:
        label = "Capital Intensive"

    return intensity, label


def calculate_fcf_conversion_rate(
    free_cash_flow: float,
    operating_profit: float,
) -> float | None:
    """
    Calculate Free Cash Flow Conversion Rate.

    Formula:
        (Free Cash Flow / Operating Profit) * 100

    Returns:
        FCF Conversion percentage.

        Returns None if operating profit is zero.
    """

    if operating_profit == 0:
        return None

    return (free_cash_flow / operating_profit) * 100


def calculate_capital_allocation_pattern(
    operating_activity: float,
    investing_activity: float,
    financing_activity: float,
    cfo_quality_score: float | None,
) -> str:
    """
    Determine the company's capital allocation pattern.

    Patterns:

        (+,-,-) -> Reinvestor
        (+,-,-) with CFO Quality > 1 -> Shareholder Returns
        (+,+,-) -> Liquidating Assets
        (-,+,+) -> Distress Signal
        (-,-,+) -> Growth Funded by Debt
        (+,+,+) -> Cash Accumulator
        (-,-,-) -> Pre-Revenue
        (+,-,+) -> Mixed

    Returns:
        Pattern label.
    """

    cfo_positive = operating_activity >= 0
    cfi_positive = investing_activity >= 0
    cff_positive = financing_activity >= 0

    if cfo_positive and not cfi_positive and not cff_positive:

        if cfo_quality_score is not None and cfo_quality_score > 1.0:
            return "Shareholder Returns"

        return "Reinvestor"

    if cfo_positive and cfi_positive and not cff_positive:
        return "Liquidating Assets"

    if not cfo_positive and cfi_positive and cff_positive:
        return "Distress Signal"

    if not cfo_positive and not cfi_positive and cff_positive:
        return "Growth Funded by Debt"

    if cfo_positive and cfi_positive and cff_positive:
        return "Cash Accumulator"

    if not cfo_positive and not cfi_positive and not cff_positive:
        return "Pre-Revenue"

    if cfo_positive and not cfi_positive and cff_positive:
        return "Mixed"

    return "Other"
