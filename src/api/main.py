"""
N100 Financial Intelligence Platform
Sprint 6 - Day 38

FastAPI Application Entry Point
"""

from __future__ import annotations

import logging
import time

from fastapi import FastAPI, Request

from src.api.routers import (
    companies,
    documents,
    health,
    peers,
    portfolio,
    screener,
    sectors,
    valuation,
)

# =============================================================================
# Logging Configuration
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

# =============================================================================
# Application Metadata
# =============================================================================

APP_VERSION = "1.0.0"

APP_START_TIME = time.time()

# =============================================================================
# FastAPI Application
# =============================================================================

app = FastAPI(
    title="N100 Financial Intelligence Platform API",
    description=(
        "REST API for the N100 Financial Intelligence Platform "
        "covering company analytics, screening, valuation, "
        "peer comparison, clustering, and portfolio statistics."
    ),
    version=APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# =============================================================================
# CORS Middleware
# =============================================================================

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],           # Internal use only
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# =============================================================================
# Request Logging Middleware
# =============================================================================


@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

    except Exception:
        import traceback

        print("\n" + "=" * 80)
        print("EXCEPTION OCCURRED")
        traceback.print_exc()
        print("=" * 80 + "\n")

        raise

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        "%s %s | %d | %.2f ms",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )

    return response


# =============================================================================
# Root Endpoint
# =============================================================================


@app.get(
    "/",
    tags=["Root"],
)
def root():
    """
    Root endpoint.
    """

    uptime = round(
        time.time() - APP_START_TIME,
        2,
    )

    return {
        "application": "N100 Financial Intelligence Platform API",
        "status": "running",
        "version": APP_VERSION,
        "uptime_seconds": uptime,
        "documentation": "/docs",
    }


# =============================================================================
# Router Registration
# =============================================================================

API_PREFIX = "/api/v1"

app.include_router(
    health.router,
    prefix=API_PREFIX,
)

app.include_router(
    companies.router,
    prefix=API_PREFIX,
)
print(">>> Companies router registered <<<")

app.include_router(
    screener.router,
    prefix=API_PREFIX,
)

app.include_router(
    sectors.router,
    prefix=API_PREFIX,
)

app.include_router(
    peers.router,
    prefix=API_PREFIX,
)

app.include_router(
    valuation.router,
    prefix=API_PREFIX,
)

app.include_router(
    portfolio.router,
    prefix=API_PREFIX,
)

app.include_router(
    documents.router,
    prefix=API_PREFIX,
)

# =============================================================================
# Startup Event
# =============================================================================


@app.on_event("startup")
async def startup_event():
    """
    Execute when FastAPI starts.
    """

    logger.info("=" * 70)
    logger.info("N100 Financial Intelligence Platform API Started")
    logger.info("Version : %s", APP_VERSION)
    logger.info("Swagger : http://127.0.0.1:8000/docs")
    logger.info("=" * 70)


# =============================================================================
# Shutdown Event
# =============================================================================


@app.on_event("shutdown")
async def shutdown_event():
    """
    Execute when FastAPI shuts down.
    """

    logger.info("API Shutdown Complete")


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
