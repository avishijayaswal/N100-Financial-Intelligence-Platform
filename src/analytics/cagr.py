"""
Compound Annual Growth Rate (CAGR) calculation functions.

This module contains reusable functions for calculating
growth metrics used throughout the Financial Intelligence Platform.
"""



def calculate_cagr(
    start_value: float,
    end_value: float,
    years: int,
) -> tuple[float | None, str | None]:
    """
    Calculate Compound Annual Growth Rate (CAGR).

    Formula:
        ((Ending Value / Starting Value) ** (1 / Years) - 1) * 100
    """

    if years <= 0:
        return None, "INSUFFICIENT"

    if start_value == 0:
        return None, "ZERO_BASE"

    if start_value > 0 and end_value < 0:
        return None, "DECLINE_TO_LOSS"

    if start_value < 0 and end_value > 0:
        return None, "TURNAROUND"

    if start_value < 0 and end_value < 0:
        return None, "BOTH_NEGATIVE"

    cagr = (((end_value / start_value) ** (1 / years)) - 1) * 100

    return cagr, None


def calculate_revenue_cagr_5yr(
    start_revenue: float,
    end_revenue: float,
) -> tuple[float | None, str | None]:
    """
    Calculate 5-year Revenue CAGR.

    This is a convenience wrapper around calculate_cagr() for
    revenue growth over a five-year period.

    Args:
        start_revenue: Revenue at the beginning of the period.
        end_revenue: Revenue at the end of the period.

    Returns:
        A tuple containing:
            - Revenue CAGR percentage (or None)
            - CAGR flag (or None)
    """

    return calculate_cagr(
        start_value=start_revenue,
        end_value=end_revenue,
        years=5,
    )


def calculate_pat_cagr_5yr(
    start_pat: float,
    end_pat: float,
) -> tuple[float | None, str | None]:
    """
    Calculate 5-year Profit After Tax (PAT) CAGR.

    This is a convenience wrapper around calculate_cagr() for
    PAT growth over a five-year period.

    Args:
        start_pat: PAT at the beginning of the period.
        end_pat: PAT at the end of the period.

    Returns:
        A tuple containing:
            - PAT CAGR percentage (or None)
            - CAGR flag (or None)
    """

    return calculate_cagr(
        start_value=start_pat,
        end_value=end_pat,
        years=5,
    )


def calculate_eps_cagr_5yr(
    start_eps: float,
    end_eps: float,
) -> tuple[float | None, str | None]:
    """
    Calculate 5-year Earnings Per Share (EPS) CAGR.

    This is a convenience wrapper around calculate_cagr() for
    EPS growth over a five-year period.

    Args:
        start_eps: EPS at the beginning of the period.
        end_eps: EPS at the end of the period.

    Returns:
        A tuple containing:
            - EPS CAGR percentage (or None)
            - CAGR flag (or None)
    """

    return calculate_cagr(
        start_value=start_eps,
        end_value=end_eps,
        years=5,
    )


def calculate_revenue_cagr_3yr(
    start_revenue: float,
    end_revenue: float,
) -> tuple[float | None, str | None]:

    return calculate_cagr(
        start_value=start_revenue,
        end_value=end_revenue,
        years=3,
    )


def calculate_pat_cagr_3yr(
    start_pat: float,
    end_pat: float,
) -> tuple[float | None, str | None]:

    return calculate_cagr(
        start_value=start_pat,
        end_value=end_pat,
        years=3,
    )


def calculate_eps_cagr_3yr(
    start_eps: float,
    end_eps: float,
) -> tuple[float | None, str | None]:

    return calculate_cagr(
        start_value=start_eps,
        end_value=end_eps,
        years=3,
    )
