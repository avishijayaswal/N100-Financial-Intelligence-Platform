"""
N100 Financial Intelligence Platform
Sprint 6 - Day 40

Screener API Router
"""

from __future__ import annotations

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
)

from src.api import crud

# =============================================================================
# Router
# =============================================================================

router = APIRouter(
    tags=["Screener"],
)

# =============================================================================
# Validation Helpers
# =============================================================================


def _validate_non_negative(
    value: float | None,
    parameter_name: str,
) -> None:
    """
    Validate that a numeric query parameter is non-negative.

    Parameters
    ----------
    value : float | None
        Query parameter value.

    parameter_name : str
        Parameter name for error reporting.

    Raises
    ------
    HTTPException
        Raised when a negative value is supplied.
    """

    if value is None:
        return

    if value < 0:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Invalid value for '{parameter_name}'. "
                "Value must be greater than or equal to 0."
            ),
        )


# =============================================================================
# GET /screener
# =============================================================================


@router.get(
    "/screener",
    summary="Run Financial Screener",
    description=(
        "Filter companies using financial metrics such as "
        "ROE, Debt-to-Equity, Free Cash Flow, CAGR and P/E."
    ),
)
def run_company_screener(
    min_roe: float | None = Query(
        default=None,
        description="Minimum Return on Equity (%)",
    ),
    max_de: float | None = Query(
        default=None,
        description="Maximum Debt-to-Equity ratio",
    ),
    min_fcf: float | None = Query(
        default=None,
        description="Minimum Free Cash Flow",
    ),
    sector: str | None = Query(
        default=None,
        description="Broad sector filter",
    ),
    min_rev_cagr_5yr: float | None = Query(
        default=None,
        description="Minimum 5-Year Revenue CAGR",
    ),
    min_pat_cagr_5yr: float | None = Query(
        default=None,
        description="Minimum 5-Year PAT CAGR",
    ),
    max_pe: float | None = Query(
        default=None,
        description="Maximum Price-to-Earnings Ratio",
    ),
):
    """
    Execute the financial screener using optional filters.
    """

    # -------------------------------------------------------------------------
    # Validate numeric parameters
    # -------------------------------------------------------------------------

    _validate_non_negative(
        min_roe,
        "min_roe",
    )

    _validate_non_negative(
        max_de,
        "max_de",
    )

    _validate_non_negative(
        min_fcf,
        "min_fcf",
    )

    _validate_non_negative(
        min_rev_cagr_5yr,
        "min_rev_cagr_5yr",
    )

    _validate_non_negative(
        min_pat_cagr_5yr,
        "min_pat_cagr_5yr",
    )

    _validate_non_negative(
        max_pe,
        "max_pe",
    )

    companies = crud.run_screener(
        min_roe=min_roe,
        max_de=max_de,
        min_fcf=min_fcf,
        sector=sector,
        min_rev_cagr_5yr=min_rev_cagr_5yr,
        min_pat_cagr_5yr=min_pat_cagr_5yr,
        max_pe=max_pe,
    )

    # -------------------------------------------------------------------------
    # Return response
    # -------------------------------------------------------------------------

    return {
        "count": len(companies),
        "companies": companies,
        "filters": {
            "min_roe": min_roe,
            "max_de": max_de,
            "min_fcf": min_fcf,
            "sector": sector,
            "min_rev_cagr_5yr": min_rev_cagr_5yr,
            "min_pat_cagr_5yr": min_pat_cagr_5yr,
            "max_pe": max_pe,
        },
    }


# =============================================================================
# Local Development
# =============================================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
