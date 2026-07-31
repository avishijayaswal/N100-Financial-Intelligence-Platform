"""
N100 Financial Intelligence Platform
Sprint 6 - Day 40

Peer Group API Router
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
    tags=["Peers"],
)

# =============================================================================
# Internal Helpers
# =============================================================================


def _validate_peer_group(
    group_name: str,
) -> str:
    """
    Validate that the peer group exists.
    """

    group_name = group_name.strip()

    if not crud.peer_group_exists(
        group_name,
    ):

        raise HTTPException(
            status_code=404,
            detail=f"Peer group '{group_name}' not found.",
        )

    return group_name


def _validate_company(
    ticker: str,
) -> str:
    """
    Validate that the company exists.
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
# GET /peers/{group_name}
# =============================================================================


@router.get(
    "/peers/{group_name}",
    summary="Get Peer Group",
    description=(
        "Return all companies belonging to the selected "
        "peer group together with percentile rankings."
    ),
)
def get_peer_group(
    group_name: str,
):
    """
    Return every company in a peer group.
    """

    group_name = _validate_peer_group(
        group_name,
    )

    companies = crud.get_peer_group(
        group_name,
    )

    return {
        "peer_group": group_name,
        "count": len(companies),
        "companies": companies,
    }


# =============================================================================
# GET /companies/{ticker}/peers/compare
# =============================================================================


@router.get(
    "/companies/{ticker}/peers/compare",
    summary="Peer Comparison",
    description=(
        "Return radar-chart comparison data including "
        "company metrics, peer-group averages and "
        "benchmark company metrics."
    ),
)
def compare_with_peers(
    ticker: str,
):
    """
    Return peer comparison data.
    """

    ticker = _validate_company(
        ticker,
    )

    comparison = crud.get_peer_comparison(
        ticker,
    )

    if comparison is None:

        raise HTTPException(
            status_code=404,
            detail=(f"No peer group assigned for '{ticker}'."),
        )

    return comparison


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
