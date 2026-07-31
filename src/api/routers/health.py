"""
N100 Financial Intelligence Platform
Sprint 6 - Day 38

Health API Router
"""

from __future__ import annotations

import time

from fastapi import APIRouter

from src.api.database import (
    database_connected,
    get_database_row_counts,
)

# =============================================================================
# Router
# =============================================================================

router = APIRouter(
    tags=["Health"],
)

# =============================================================================
# Startup Timer
# =============================================================================

START_TIME = time.time()

API_VERSION = "1.0.0"

# =============================================================================
# Health Endpoint
# =============================================================================


@router.get(
    "/health",
    summary="API Health Check",
)
def health_check():
    """
    Return API health information.
    """

    uptime = round(
        time.time() - START_TIME,
        2,
    )

    return {
        "status": ("ok" if database_connected() else "database_error"),
        "db_row_counts": get_database_row_counts(),
        "uptime_seconds": uptime,
        "version": API_VERSION,
    }
