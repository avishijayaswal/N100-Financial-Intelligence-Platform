"""
N100 Financial Intelligence Platform
Sprint 6 - Day 43

Memory Usage Test
"""

from __future__ import annotations

import gc
import os

import psutil

from src.dashboard.utils.db import get_company_dashboard

PROCESS = psutil.Process(os.getpid())


def memory_mb() -> float:
    return PROCESS.memory_info().rss / 1024 / 1024


def test_dashboard_memory():
    """
    Dashboard loading should not continuously
    increase memory usage.
    """

    before = memory_mb()

    for _ in range(30):
        get_company_dashboard("TCS")
        gc.collect()

    after = memory_mb()

    growth = after - before

    print(f"\nMemory Before : {before:.2f} MB")
    print(f"Memory After  : {after:.2f} MB")
    print(f"Growth        : {growth:.2f} MB")

    assert growth < 50
