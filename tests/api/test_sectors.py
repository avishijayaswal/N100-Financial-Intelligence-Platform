"""
N100 Financial Intelligence Platform
Sprint 6 - Day 42

API Tests - Sector Endpoints
"""

from __future__ import annotations

import pytest

# =============================================================================
# GET /api/v1/sectors
# =============================================================================


def test_get_sector_summary(
    client,
):
    """
    Verify sector summary endpoint returns all sectors.
    """

    response = client.get(
        "/api/v1/sectors",
    )

    assert response.status_code == 200

    payload = response.json()

    assert "count" in payload
    assert "sectors" in payload

    sectors = payload["sectors"]

    assert isinstance(
        sectors,
        list,
    )

    assert payload["count"] == len(sectors)

    assert payload["count"] == 10
    assert len(sectors) == 10


# =============================================================================
# GET /api/v1/sectors/{sector}/companies
# =============================================================================


def test_get_it_sector_companies(
    client,
):
    """
    Verify IT sector endpoint returns only IT companies.
    """

    response = client.get(
        "/api/v1/sectors/Information Technology/companies",
    )

    assert response.status_code == 200

    payload = response.json()

    assert "sector" in payload
    assert "companies" in payload

    assert payload["sector"] == "Information Technology"

    companies = payload["companies"]

    assert len(companies) > 0

    for company in companies:

        assert company["broad_sector"] == "Information Technology"


# =============================================================================
# Invalid Sector
# =============================================================================


def test_invalid_sector_returns_404(
    client,
):
    """
    Verify requesting an unknown sector returns HTTP 404.
    """

    response = client.get(
        "/api/v1/sectors/INVALID/companies",
    )

    assert response.status_code == 404

    payload = response.json()

    assert "detail" in payload

    assert payload["detail"] == "Sector 'INVALID' not found."


# =============================================================================
# Local Development
# =============================================================================

if __name__ == "__main__":

    pytest.main(
        [
            __file__,
            "-v",
        ]
    )
