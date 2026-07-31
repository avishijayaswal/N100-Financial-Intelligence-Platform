"""
N100 Financial Intelligence Platform
Sprint 6 - Day 42

Companies API Tests
"""

from __future__ import annotations

# =============================================================================
# GET /companies
# =============================================================================


def test_get_all_companies(
    client,
    api_prefix,
    expected_company_count,
):
    """
    Verify the companies endpoint returns
    all expected companies.
    """

    response = client.get(
        f"{api_prefix}/companies",
    )

    assert response.status_code == 200

    data = response.json()

    assert "count" in data
    assert "companies" in data

    assert data["count"] == expected_company_count

    assert isinstance(
        data["companies"],
        list,
    )

    assert (
        len(
            data["companies"],
        )
        == expected_company_count
    )


# =============================================================================
# Company List Response Structure
# =============================================================================


def test_company_list_structure(
    client,
    api_prefix,
):
    """
    Verify each company contains the
    expected response fields.
    """

    response = client.get(
        f"{api_prefix}/companies",
    )

    assert response.status_code == 200

    companies = response.json()["companies"]

    assert len(companies) > 0

    company = companies[0]

    expected_fields = {
        "id",
        "company_name",
        "broad_sector",
        "sub_sector",
        "market_cap_category",
        "roe_pct",
        "roce_pct",
    }

    assert set(company.keys()) == expected_fields

    assert isinstance(
        company["id"],
        str,
    )

    assert isinstance(
        company["company_name"],
        str,
    )

    assert isinstance(
        company["broad_sector"],
        str,
    )

    assert isinstance(
        company["sub_sector"],
        str,
    )

    assert isinstance(
        company["market_cap_category"],
        str,
    )

    assert company["roe_pct"] is None or isinstance(
        company["roe_pct"],
        (int, float),
    )

    assert company["roce_pct"] is None or isinstance(
        company["roce_pct"],
        (int, float),
    )


# =============================================================================
# GET /companies/{ticker}
# =============================================================================


def test_get_company_profile(
    client,
    api_prefix,
    valid_company,
):
    """
    Verify the company profile endpoint
    returns the expected company.
    """

    response = client.get(
        f"{api_prefix}/companies/{valid_company}",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == "TCS"

    assert data["company_name"] == "Tata Consultancy Services Ltd"

    assert data["broad_sector"] == "Information Technology"

    assert data["sub_sector"] == "IT Services"

    assert data["market_cap_category"] == "Large Cap"

    assert "latest_ratios" in data

    assert "latest_market_cap" in data

    assert data["latest_ratios"]["company_id"] == "TCS"

    assert data["latest_market_cap"]["company_id"] == "TCS"


# =============================================================================
# Invalid Company
# =============================================================================


def test_get_invalid_company_returns_404(
    client,
    api_prefix,
    invalid_company,
):
    """
    Verify requesting an invalid company
    returns HTTP 404.
    """

    response = client.get(
        f"{api_prefix}/companies/{invalid_company}",
    )

    assert response.status_code == 404

    data = response.json()

    assert "detail" in data

    assert data["detail"] == f"Company '{invalid_company}' not found."


# =============================================================================
# Company Profile Structure
# =============================================================================


def test_company_profile_response_structure(
    client,
    api_prefix,
    valid_company,
):
    """
    Verify the company profile response
    contains the expected fields.
    """

    response = client.get(
        f"{api_prefix}/companies/{valid_company}",
    )

    assert response.status_code == 200

    data = response.json()

    expected_fields = {
        "id",
        "company_logo",
        "company_name",
        "chart_link",
        "about_company",
        "website",
        "nse_profile",
        "bse_profile",
        "face_value",
        "book_value",
        "roce_percentage",
        "roe_percentage",
        "broad_sector",
        "sub_sector",
        "market_cap_category",
        "index_weight_pct",
        "latest_ratios",
        "latest_market_cap",
    }

    assert set(data.keys()) == expected_fields
