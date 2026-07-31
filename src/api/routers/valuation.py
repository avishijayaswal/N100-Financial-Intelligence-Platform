"""
N100 Financial Intelligence Platform
Sprint 6 - Day 40

Valuation API Router
"""

from __future__ import annotations

from fastapi import (
    APIRouter,
    HTTPException,
)

from src.api import crud

# =============================================================================
# Router
# =============================================================================

router = APIRouter(
    tags=["Valuation"],
)

# =============================================================================
# Internal Helpers
# =============================================================================


def _validate_company(
    ticker: str,
) -> str:
    """
    Validate that the supplied company ticker exists.
    """

    ticker = ticker.upper().strip()

    if not crud.company_exists(
        ticker,
    ):

        raise HTTPException(
            status_code=404,
            detail=f"Company '{ticker}' not found.",
        )

    return ticker


# =============================================================================
# GET /market-cap/{ticker}
# =============================================================================


@router.get(
    "/market-cap/{ticker}",
    summary="Historical Valuation Multiples",
    description=(
        "Return historical valuation metrics "
        "including P/E, P/B, EV/EBITDA and "
        "Dividend Yield."
    ),
)
def get_market_cap_history(
    ticker: str,
):
    """
    Return historical market valuation metrics
    for a company.
    """

    ticker = _validate_company(
        ticker,
    )

    history = crud.get_market_cap_history(
        ticker,
    )

    return {
        "ticker": ticker,
        "count": len(history),
        "valuation_history": history,
    }
