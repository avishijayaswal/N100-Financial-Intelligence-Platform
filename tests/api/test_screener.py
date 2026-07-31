"""
N100 Financial Intelligence Platform
Sprint 6 - Day 42

Screener API Tests
"""

from __future__ import annotations

# =============================================================================
# GET /screener
# =============================================================================


def test_screener_returns_success(
    client,
    api_prefix,
):
    """
    Verify the screener endpoint responds
    successfully.
    """

    response = client.get(
        f"{api_prefix}/screener",
    )

    assert response.status_code == 200

    data = response.json()

    assert "count" in data

    assert "companies" in data

    assert "filters" in data

    assert isinstance(
        data["companies"],
        list,
    )

    assert data["count"] == len(
        data["companies"],
    )


# =============================================================================
# Screener Filters
# =============================================================================


def test_screener_minimum_roe_filter(
    client,
    api_prefix,
    sample_screener_filters,
):
    """
    Verify the ROE filter returns only
    companies meeting the minimum ROE.
    """

    response = client.get(
        f"{api_prefix}/screener",
        params=sample_screener_filters,
    )

    assert response.status_code == 200

    data = response.json()

    assert "companies" in data

    companies = data["companies"]

    assert len(companies) > 0

    for company in companies:

        assert company["roe_pct"] is not None

        assert company["roe_pct"] >= sample_screener_filters["min_roe"]

    assert data["filters"]["min_roe"] == sample_screener_filters["min_roe"]


# =============================================================================
# Invalid Parameters
# =============================================================================


def test_screener_invalid_parameter_returns_400(
    client,
    api_prefix,
):
    """
    Verify invalid screener parameters
    return HTTP 400.
    """

    response = client.get(
        f"{api_prefix}/screener",
        params={
            "min_roe": -1,
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert "detail" in data

    assert data["detail"] == (
        "Invalid value for 'min_roe'. " "Value must be greater than or equal to 0."
    )


# =============================================================================
# Response Structure
# =============================================================================


def test_screener_response_structure(
    client,
    api_prefix,
):
    """
    Verify the screener response contains
    the expected top-level fields.
    """

    response = client.get(
        f"{api_prefix}/screener",
    )

    assert response.status_code == 200

    data = response.json()

    expected_fields = {
        "count",
        "companies",
        "filters",
    }

    assert set(data.keys()) == expected_fields

    assert isinstance(
        data["count"],
        int,
    )

    assert isinstance(
        data["companies"],
        list,
    )

    assert isinstance(
        data["filters"],
        dict,
    )
