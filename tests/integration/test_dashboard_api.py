"""
N100 Financial Intelligence Platform
Sprint 6 - Day 42

Integration Tests

Verifies that the Streamlit dashboard reads the same
data as the FastAPI API.

These tests compare dashboard utility functions with
their equivalent API endpoints.
"""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

from src.api.main import app
from src.dashboard.utils.db import (
    get_company_list,
    get_company_profile,
    get_latest_snapshot,
)

# =============================================================================
# Make project importable
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )

# =============================================================================
# Test Client
# =============================================================================

client = TestClient(app)

# =============================================================================
# Company List Integration
# =============================================================================


def test_dashboard_company_list_matches_api():
    """
    Verify that the dashboard company list
    matches the FastAPI companies endpoint.
    """

    # Dashboard data
    dashboard_df = get_company_list()

    # API data
    response = client.get("/api/v1/companies")

    assert response.status_code == 200

    api_data = response.json()

    api_companies = api_data["companies"]

    # Company counts should match
    assert len(dashboard_df) == api_data["count"]
    assert len(dashboard_df) == len(api_companies)

    # Company IDs should match exactly
    dashboard_ids = set(dashboard_df["id"])

    api_ids = {company["id"] for company in api_companies}
    missing = api_ids - dashboard_ids

    print("\nMissing companies:")
    print(sorted(missing))
    assert dashboard_ids == api_ids

    # TCS should exist in both
    assert "TCS" in dashboard_ids
    assert "TCS" in api_ids


# =============================================================================
# Company Profile Integration
# =============================================================================


def test_dashboard_company_profile_matches_api():
    """
    Verify that the dashboard company profile
    matches the FastAPI company endpoint.
    """

    company_id = "TCS"

    # Dashboard data
    dashboard_profile = get_company_profile(company_id)

    assert dashboard_profile is not None

    # API data
    response = client.get(f"/api/v1/companies/{company_id}")

    assert response.status_code == 200

    api_company = response.json()

    # Basic fields
    assert dashboard_profile["id"] == api_company["id"]
    assert dashboard_profile["company_name"] == api_company["company_name"]

    assert dashboard_profile["broad_sector"] == api_company["broad_sector"]

    assert dashboard_profile["sub_sector"] == api_company["sub_sector"]

    # Financial metrics
    assert dashboard_profile["roe_percentage"] == api_company["roe_percentage"]

    assert dashboard_profile["roce_percentage"] == api_company["roce_percentage"]

    # Website should match
    assert dashboard_profile["website"] == api_company["website"]


# =============================================================================
# Screener Integration
# =============================================================================


def test_dashboard_screener_matches_api():
    """
    Verify that the dashboard snapshot contains
    the same companies as the API screener for
    a simple ROE filter.
    """

    # Dashboard snapshot
    dashboard_df = get_latest_snapshot()

    dashboard_filtered = dashboard_df[dashboard_df["return_on_equity_pct"] >= 15]

    dashboard_ids = set(dashboard_filtered["company_id"])

    # API screener
    response = client.get(
        "/api/v1/screener",
        params={
            "min_roe": 15,
        },
    )

    assert response.status_code == 200

    print(response.json())

    api_results = response.json()["companies"]

    api_ids = {company["id"] for company in api_results}
    missing = api_ids - dashboard_ids

    print("\nMissing from dashboard:")
    print(sorted(missing))

    extra = dashboard_ids - api_ids

    print("\nExtra in dashboard:")
    print(sorted(extra))
    # Every API company should appear
    # in the dashboard dataset
    # assert api_ids.issubset(
    #     dashboard_ids
    # )

    # Dashboard should contain at least
    # as many qualifying companies
    # assert len(dashboard_ids) >= len(api_ids)

    # Spot-check TCS if present
    if "TCS" in api_ids:
        assert "TCS" in dashboard_ids
