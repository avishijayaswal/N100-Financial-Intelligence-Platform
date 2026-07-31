"""
N100 Financial Intelligence Platform
Sprint 6 - Day 42

Shared Pytest Configuration

This module provides reusable fixtures for all
FastAPI API tests.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api.main import app

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "nifty100.db"

# =============================================================================
# Test Client Fixture
# =============================================================================


@pytest.fixture(scope="session")
def client():
    """
    Shared FastAPI TestClient.

    Created once for the complete test session.
    """

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def api_client():
    """
    Alias for the shared FastAPI TestClient used by
    integration tests.
    """

    with TestClient(app) as test_client:
        yield test_client


# =============================================================================
# Shared API Configuration
# =============================================================================

API_PREFIX = "/api/v1"

EXPECTED_TABLES = {
    "companies",
    "profitandloss",
    "balancesheet",
    "cashflow",
    "financial_ratios",
    "sectors",
    "peer_groups",
    "peer_percentiles",
    "market_cap",
    "documents",
}

EXPECTED_COMPANY_COUNT = 92

EXPECTED_SECTOR_COUNT = 11

# =============================================================================
# Validation Fixtures
# =============================================================================


@pytest.fixture(scope="session")
def api_prefix():
    """
    Shared API prefix.
    """

    return API_PREFIX


@pytest.fixture(scope="session")
def expected_tables():
    """
    Expected database tables returned by the
    health endpoint.
    """

    return EXPECTED_TABLES


@pytest.fixture(scope="session")
def expected_company_count():
    """
    Expected number of companies.
    """

    return EXPECTED_COMPANY_COUNT


@pytest.fixture(scope="session")
def expected_sector_count():
    """
    Expected number of broad sectors.
    """

    return EXPECTED_SECTOR_COUNT


@pytest.fixture(scope="session", autouse=True)
def verify_database_exists():
    """
    Ensure the project database exists before
    executing any tests.
    """

    assert DATABASE_PATH.exists(), f"Database not found:\n{DATABASE_PATH}"


# =============================================================================
# Reusable Test Data
# =============================================================================


@pytest.fixture(scope="session")
def valid_company():
    """
    Company ticker guaranteed to exist.
    """

    return "TCS"


@pytest.fixture(scope="session")
def invalid_company():
    """
    Company ticker guaranteed not to exist.
    """

    return "INVALID"


@pytest.fixture(scope="session")
def valid_sector():
    """
    Sector used throughout API tests.
    """

    return "Information Technology"


@pytest.fixture(scope="session")
def invalid_sector():
    """
    Sector guaranteed not to exist.
    """

    return "UNKNOWN_SECTOR"


@pytest.fixture(scope="session")
def sample_screener_filters():
    """
    Default screener filters used by
    integration tests.
    """

    return {
        "min_roe": 15,
    }
