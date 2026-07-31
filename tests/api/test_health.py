"""
N100 Financial Intelligence Platform
Sprint 6 - Day 42

Health API Tests
"""

from __future__ import annotations

# =============================================================================
# GET /health
# =============================================================================


def test_health_endpoint_returns_success(
    client,
    api_prefix,
):
    """
    Verify the health endpoint responds successfully.
    """

    response = client.get(
        f"{api_prefix}/health",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"

    assert "version" in data

    assert "uptime_seconds" in data

    assert "db_row_counts" in data


# =============================================================================
# Database Table Validation
# =============================================================================


def test_health_endpoint_contains_all_tables(
    client,
    api_prefix,
    expected_tables,
):
    """
    Verify the health endpoint returns all
    required database tables.
    """

    response = client.get(
        f"{api_prefix}/health",
    )

    assert response.status_code == 200

    data = response.json()

    row_counts = data["db_row_counts"]

    assert isinstance(
        row_counts,
        dict,
    )

    assert len(row_counts) == len(
        expected_tables,
    )

    assert (
        set(
            row_counts.keys(),
        )
        == expected_tables
    )

    for table_name in expected_tables:

        assert table_name in row_counts

        assert isinstance(
            row_counts[table_name],
            int,
        )

        assert row_counts[table_name] >= 0


# =============================================================================
# Response Structure Validation
# =============================================================================


def test_health_endpoint_response_structure(
    client,
    api_prefix,
):
    """
    Verify the health endpoint returns the
    expected response structure.
    """

    response = client.get(
        f"{api_prefix}/health",
    )

    assert response.status_code == 200

    data = response.json()

    expected_keys = {
        "status",
        "db_row_counts",
        "uptime_seconds",
        "version",
    }

    assert set(data.keys()) == expected_keys

    assert isinstance(
        data["status"],
        str,
    )

    assert isinstance(
        data["db_row_counts"],
        dict,
    )

    assert isinstance(
        data["uptime_seconds"],
        (int, float),
    )

    assert isinstance(
        data["version"],
        str,
    )

    assert data["uptime_seconds"] >= 0
