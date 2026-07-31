"""
N100 Financial Intelligence Platform
Sprint 6 - Day 40

Documents API Router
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
    tags=["Documents"],
)

# =============================================================================
# Helpers
# =============================================================================


def _validate_company(
    ticker: str,
) -> str:
    """
    Validate company ticker.
    """

    ticker = ticker.upper().strip()

    if not crud.company_exists(ticker):

        raise HTTPException(
            status_code=404,
            detail=f"Company '{ticker}' not found.",
        )

    return ticker


# =============================================================================
# GET /documents/{ticker}
# =============================================================================


@router.get(
    "/documents/{ticker}",
    summary="Company Documents",
    description=(
        "Return annual report links and URL validation " "status for a company."
    ),
)
def get_documents(
    ticker: str,
):
    """
    Return company annual reports.
    """

    ticker = _validate_company(
        ticker,
    )

    documents = crud.get_company_documents_with_validation(
        ticker,
    )

    return {
        "company": ticker,
        "count": len(documents),
        "documents": documents,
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
