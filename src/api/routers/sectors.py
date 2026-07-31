"""
N100 Financial Intelligence Platform
Sprint 6 - Day 40

Sector API Router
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
    tags=["Sectors"],
)

# =============================================================================
# Internal Helpers
# =============================================================================


def _validate_sector(
    sector: str,
) -> str:
    """
    Validate that a broad sector exists.
    """

    sector = sector.strip()

    if not crud.sector_exists(sector):

        raise HTTPException(
            status_code=404,
            detail=f"Sector '{sector}' not found.",
        )

    return sector


# =============================================================================
# GET /sectors
# =============================================================================


@router.get(
    "/sectors",
    summary="Get Sector Summary",
    description=("Return summary statistics for every broad sector."),
)
def get_sector_summary():
    """
    Return all broad sectors with summary statistics.
    """

    sectors = crud.get_sector_summary()

    return {
        "count": len(sectors),
        "sectors": sectors,
    }


# =============================================================================
# GET /sectors/{sector}/companies
# =============================================================================


@router.get(
    "/sectors/{sector}/companies",
    summary="Get Companies in Sector",
    description=("Return all companies belonging to the selected " "broad sector."),
)
def get_sector_companies(
    sector: str,
):
    """
    Return all companies for a broad sector.
    """

    sector = _validate_sector(
        sector,
    )

    companies = crud.get_sector_companies(
        sector,
    )

    return {
        "sector": sector,
        "count": len(companies),
        "companies": companies,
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
