"""
N100 Financial Intelligence Platform
Sprint 6 - Day 40

Portfolio Statistics API Router
"""

from __future__ import annotations

from fastapi import APIRouter

from src.api import crud

# =============================================================================
# Router
# =============================================================================

router = APIRouter(
    tags=["Portfolio"],
)

# =============================================================================
# GET /portfolio/stats
# =============================================================================


@router.get(
    "/portfolio/stats",
    summary="Portfolio Statistics",
    description=(
        "Return the pre-generated portfolio "
        "statistics containing percentiles, "
        "mean and standard deviation for "
        "all tracked KPIs."
    ),
)
def get_portfolio_statistics():
    """
    Return portfolio statistics.
    """

    statistics = crud.load_portfolio_statistics()

    return {
        "count": len(statistics),
        "portfolio_statistics": statistics,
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
