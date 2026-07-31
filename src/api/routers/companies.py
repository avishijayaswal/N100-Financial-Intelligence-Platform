"""
N100 Financial Intelligence Platform
Sprint 6 - Day 39

Company API Router
"""

from __future__ import annotations

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
)
from fastapi.responses import FileResponse

from src.api import crud

print(">>> Companies router imported <<<")

# =============================================================================
# Router
# =============================================================================

router = APIRouter(
    tags=["Companies"],
)

# =============================================================================
# Internal Helpers
# =============================================================================


def _validate_company(
    ticker: str,
) -> str:
    """
    Validate that the supplied company ticker exists.

    Returns
    -------
    str
        Normalized ticker.

    Raises
    ------
    HTTPException
        404 when ticker does not exist.
    """

    ticker = ticker.upper().strip()

    if not crud.company_exists(ticker):

        raise HTTPException(
            status_code=404,
            detail=f"Company '{ticker}' not found.",
        )

    return ticker


# =============================================================================
# GET /companies
# =============================================================================
@router.get(
    "/companies",
    summary="Get all companies",
    description=(
        "Return all companies with sector information " "and latest ROE/ROCE values."
    ),
)
def get_companies(
    sector: str | None = Query(
        default=None,
        description="Filter by broad sector",
    ),
    market_cap_category: str | None = Query(
        default=None,
        description="Filter by market cap category",
    ),
    search: str | None = Query(
        default=None,
        description="Partial company name or ticker",
    ),
):
    """
    Return company master list.
    """

    companies = crud.get_all_companies(
        sector=sector,
        market_cap_category=market_cap_category,
        search=search,
    )

    return {
        "count": len(companies),
        "companies": companies,
    }


# =============================================================================
# GET /companies/{ticker}
# =============================================================================


@router.get(
    "/companies/{ticker}",
    summary="Get company profile",
    description=(
        "Return complete company profile with " "sector information and latest KPIs."
    ),
)
def get_company_profile(
    ticker: str,
):
    """
    Return a complete company profile.
    """

    ticker = _validate_company(
        ticker,
    )

    profile = crud.get_company_profile(
        ticker,
    )

    if profile is None:

        raise HTTPException(
            status_code=404,
            detail=f"Company '{ticker}' not found.",
        )

    return profile


# =============================================================================
# GET /companies/{ticker}/pl
# =============================================================================


@router.get(
    "/companies/{ticker}/pl",
    summary="Get Profit & Loss history",
    description=("Return Profit & Loss history for the selected company."),
)
def get_profit_loss_history(
    ticker: str,
    from_year: str | None = Query(
        default=None,
        description="Start year (e.g. 2019, Mar 2019, Mar-19)",
    ),
    to_year: str | None = Query(
        default=None,
        description="End year (e.g. 2024, Mar 2024, Mar-24)",
    ),
):
    """
    Return Profit & Loss history.
    """

    ticker = _validate_company(
        ticker,
    )

    history = crud.get_profit_loss(
        ticker=ticker,
        from_year=from_year,
        to_year=to_year,
    )

    return {
        "ticker": ticker,
        "count": len(history),
        "profit_loss": history,
    }


# =============================================================================
# GET /companies/{ticker}/bs
# =============================================================================


@router.get(
    "/companies/{ticker}/bs",
    summary="Get Balance Sheet history",
    description=("Return Balance Sheet history for the selected company."),
)
def get_balance_sheet_history(
    ticker: str,
    from_year: str | None = Query(
        default=None,
        description="Start year",
    ),
    to_year: str | None = Query(
        default=None,
        description="End year",
    ),
):
    """
    Return Balance Sheet history.
    """

    ticker = _validate_company(
        ticker,
    )

    history = crud.get_balance_sheet(
        ticker=ticker,
        from_year=from_year,
        to_year=to_year,
    )

    return {
        "ticker": ticker,
        "count": len(history),
        "balance_sheet": history,
    }


# =============================================================================
# GET /companies/{ticker}/cashflow
# =============================================================================


@router.get(
    "/companies/{ticker}/cashflow",
    summary="Get Cash Flow history",
    description=("Return Cash Flow history for the selected company."),
)
def get_cashflow_history(
    ticker: str,
    from_year: str | None = Query(
        default=None,
        description="Start year",
    ),
    to_year: str | None = Query(
        default=None,
        description="End year",
    ),
):
    """
    Return Cash Flow history.
    """

    ticker = _validate_company(
        ticker,
    )

    history = crud.get_cashflow(
        ticker=ticker,
        from_year=from_year,
        to_year=to_year,
    )

    return {
        "ticker": ticker,
        "count": len(history),
        "cashflow": history,
    }


# =============================================================================
# GET /companies/{ticker}/ratios
# =============================================================================


@router.get(
    "/companies/{ticker}/ratios",
    summary="Get Financial Ratios",
    description=("Return computed financial ratios for the selected company."),
)
def get_financial_ratios(
    ticker: str,
    year: str | None = Query(
        default=None,
        description="Optional year filter",
    ),
):
    """
    Return financial ratios.
    """

    ticker = _validate_company(
        ticker,
    )

    ratios = crud.get_ratios(
        ticker=ticker,
        year=year,
    )

    return {
        "ticker": ticker,
        "count": len(ratios),
        "ratios": ratios,
    }


# =============================================================================
# GET /companies/{ticker}/tearsheet
# =============================================================================


@router.get(
    "/companies/{ticker}/tearsheet",
    summary="Download Company Tearsheet",
    description=("Download the pre-generated PDF tearsheet for a company."),
    response_class=FileResponse,
)
def download_tearsheet(
    ticker: str,
):
    """
    Download the company's PDF tearsheet.
    """

    ticker = _validate_company(
        ticker,
    )

    pdf_path = crud.get_tearsheet_path(
        ticker,
    )

    if pdf_path is None:

        raise HTTPException(
            status_code=404,
            detail=(f"Tearsheet PDF for '{ticker}' " "does not exist."),
        )

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"{ticker}.pdf",
    )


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
