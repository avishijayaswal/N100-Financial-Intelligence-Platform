"""
N100 Financial Intelligence Platform
Sprint 6 - Day 43

API Load Test

Runs 10 concurrent requests against the Screener API
and measures response times.
"""

from __future__ import annotations

import statistics
import threading
import time

import requests

# =============================================================================
# Configuration
# =============================================================================

API_URL = "http://127.0.0.1:8000/api/v1/screener"

NUMBER_OF_REQUESTS = 10

TIMEOUT_SECONDS = 30

# =============================================================================
# Shared Results
# =============================================================================

response_times: list[float] = []
status_codes: list[int] = []
errors: list[str] = []

lock = threading.Lock()

# =============================================================================
# Worker
# =============================================================================


def worker(request_number: int) -> None:
    """
    Execute one API request and record timing.
    """

    start = time.perf_counter()

    try:

        response = requests.get(
            API_URL,
            timeout=TIMEOUT_SECONDS,
        )

        elapsed = time.perf_counter() - start

        with lock:

            response_times.append(elapsed)
            status_codes.append(response.status_code)

            print(
                f"Request {request_number:02d} "
                f"| Status {response.status_code} "
                f"| {elapsed:.3f} sec"
            )

    except Exception as exc:

        elapsed = time.perf_counter() - start

        with lock:

            response_times.append(elapsed)
            errors.append(str(exc))

            print(
                f"Request {request_number:02d} "
                f"| FAILED "
                f"| {elapsed:.3f} sec"
            )


# =============================================================================
# Main
# =============================================================================


def main() -> None:
    """
    Run concurrent load test.
    """

    print("=" * 70)
    print("SPRINT 6 - DAY 43")
    print("FASTAPI LOAD TEST")
    print("=" * 70)
    print()

    threads: list[threading.Thread] = []

    overall_start = time.perf_counter()

    for i in range(NUMBER_OF_REQUESTS):

        thread = threading.Thread(
            target=worker,
            args=(i + 1,),
        )

        threads.append(thread)

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    overall_time = time.perf_counter() - overall_start

    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)

    successful = sum(code == 200 for code in status_codes)

    print(f"Successful Requests : {successful}/{NUMBER_OF_REQUESTS}")
    print(f"Failed Requests     : {len(errors)}")

    if response_times:

        print(
            f"Average Time        : "
            f"{statistics.mean(response_times):.3f} sec"
        )

        print(
            f"Minimum Time        : "
            f"{min(response_times):.3f} sec"
        )

        print(
            f"Maximum Time        : "
            f"{max(response_times):.3f} sec"
        )

    print(f"Total Time          : {overall_time:.3f} sec")
    print()

    if (
        successful == NUMBER_OF_REQUESTS
        and overall_time <= 10
    ):

        print("PASS")
        print("Target achieved: 10 concurrent requests under 10 seconds.")

    else:

        print("FAIL")
        print("Performance target not achieved.")

    if errors:

        print()
        print("Errors:")

        for error in errors:
            print("-", error)

    print()
    print("=" * 70)
    print("LOAD TEST COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()