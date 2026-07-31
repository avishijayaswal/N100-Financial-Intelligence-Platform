"""
Validate financial ratio edge cases.

This script performs validation checks on computed financial ratios
generated during Sprint 2.

Responsibilities
----------------
1. Recompute ROCE using reusable analytics functions.
2. Compare computed ROCE with companies.roce_percentage.
3. Compare computed ROE with financial_ratios.return_on_equity_pct.
4. Suppress ROCE benchmark evaluation for Financial companies.
5. Generate:
    - output/ratio_edge_cases.log
    - output/sector_roce_notes.csv
"""

from __future__ import annotations

import csv
import logging
import os
import re
import sqlite3

from src.analytics.ratios import (
    calculate_return_on_capital_employed,
)

DATABASE_PATH = "nifty100.db"

OUTPUT_FOLDER = "output"

LOG_FILE = os.path.join(
    OUTPUT_FOLDER,
    "ratio_edge_cases.log",
)

SECTOR_NOTES_FILE = os.path.join(
    OUTPUT_FOLDER,
    "sector_roce_notes.csv",
)

ROCE_THRESHOLD = 5.0
ROE_THRESHOLD = 5.0


def get_connection() -> sqlite3.Connection:
    """
    Create SQLite connection.
    """

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def configure_logger() -> logging.Logger:
    """
    Configure logger.

    Returns
    -------
    logging.Logger
    """

    os.makedirs(
        OUTPUT_FOLDER,
        exist_ok=True,
    )

    logger = logging.getLogger("ratio_edge_cases")

    logger.setLevel(logging.INFO)

    logger.handlers.clear()

    handler = logging.FileHandler(
        LOG_FILE,
        mode="w",
        encoding="utf-8",
    )

    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    handler.setFormatter(formatter)

    logger.addHandler(handler)

    return logger


def extract_year(
    year_text: str,
) -> int:
    """
    Convert year string into sortable integer.

    Examples
    --------
    Mar 2015 -> 2015
    Dec 2012 -> 2012
    Mar-17 -> 2017
    """

    if year_text is None:
        return 0

    match = re.search(
        r"(20\d{2})$",
        str(year_text),
    )

    if match:
        return int(match.group(1))

    match = re.search(
        r"-(\d{2})$",
        str(year_text),
    )

    if match:
        return 2000 + int(match.group(1))

    return 0


def categorize_difference(
    difference: float,
) -> str:
    """
    Categorize anomaly.

    <=10%
        Version Difference

    <=20%
        Formula Discrepancy

    >20%
        Data Source Issue
    """

    if difference <= 10:
        return "Version Difference"

    if difference <= 20:
        return "Formula Discrepancy"

    return "Data Source Issue"


def load_latest_records(
    cursor: sqlite3.Cursor,
) -> list[sqlite3.Row]:
    """
    Load all company-year records.

    Latest year for every company will be selected later.
    """

    cursor.execute("""
        SELECT

            c.id AS company_id,
            c.company_name,

            c.roce_percentage,
            c.roe_percentage,

            s.broad_sector,

            p.year,
            p.operating_profit,
            p.other_income,

            b.equity_capital,
            b.reserves,
            b.borrowings,

            fr.return_on_equity_pct

        FROM companies c

        LEFT JOIN sectors s
            ON c.id = s.company_id

        LEFT JOIN profitandloss p
            ON c.id = p.company_id

        LEFT JOIN balancesheet b
            ON p.company_id = b.company_id
           AND p.year = b.year

        LEFT JOIN financial_ratios fr
            ON p.company_id = fr.company_id
           AND p.year = fr.year

        ORDER BY
            c.id,
            p.year
        """)

    rows = cursor.fetchall()

    latest = {}

    for row in rows:

        company = row["company_id"]

        year = extract_year(
            row["year"],
        )

        if company not in latest or year > latest[company][0]:
            latest[company] = (
                year,
                row,
            )

    return [item[1] for item in latest.values()]


def validate_ratios(
    rows: list[sqlite3.Row],
    logger: logging.Logger,
) -> tuple[int, int, int]:
    """
    Validate ROCE and ROE values.

    Returns
    -------
    tuple
        (
            roce_anomalies,
            roe_anomalies,
            financial_companies
        )
    """

    roce_anomalies = 0
    roe_anomalies = 0
    financial_companies = 0

    with open(
        SECTOR_NOTES_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as csv_file:

        writer = csv.writer(csv_file)

        writer.writerow(
            [
                "company_id",
                "company_name",
                "sector",
                "note",
            ]
        )

        for row in rows:

            company_id = row["company_id"]
            company_name = row["company_name"]

            broad_sector = (
                row["broad_sector"] if row["broad_sector"] is not None else ""
            )

            year = row["year"]

            # ==========================================
            # Compute ROCE
            # ==========================================

            computed_roce = calculate_return_on_capital_employed(
                row["operating_profit"],
                row["other_income"],
                row["equity_capital"],
                row["reserves"],
                row["borrowings"],
            )

            source_roce = row["roce_percentage"]

            source_roe = row["roe_percentage"]

            computed_roe = row["return_on_equity_pct"]

            # ==========================================
            # Financial Sector Carve-Out
            # ==========================================

            if broad_sector.lower() == "financials":

                financial_companies += 1

                writer.writerow(
                    [
                        company_id,
                        company_name,
                        broad_sector,
                        (
                            "ROCE interpreted using "
                            "sector-relative approach. "
                            "Absolute benchmark suppressed."
                        ),
                    ]
                )
                continue
            # ==========================================
            # ROCE Validation
            # ==========================================

            if computed_roce is not None and source_roce is not None:

                difference = abs(computed_roce - source_roce)

                if difference > ROCE_THRESHOLD:

                    roce_anomalies += 1

                    category = categorize_difference(difference)

                    logger.warning(
                        "ROCE | Company=%s | Year=%s | "
                        "Computed=%.2f | Source=%.2f | "
                        "Difference=%.2f | Category=%s",
                        company_id,
                        year,
                        computed_roce,
                        source_roce,
                        difference,
                        category,
                    )

            # ==========================================
            # ROE Validation
            # ==========================================

            if computed_roe is not None and source_roe is not None:

                difference = abs(computed_roe - source_roe)

                if difference > ROE_THRESHOLD:

                    roe_anomalies += 1

                    category = categorize_difference(difference)

                    logger.warning(
                        "ROE | Company=%s | Year=%s | "
                        "Computed=%.2f | Source=%.2f | "
                        "Difference=%.2f | Category=%s",
                        company_id,
                        year,
                        computed_roe,
                        source_roe,
                        difference,
                        category,
                    )

    return (
        roce_anomalies,
        roe_anomalies,
        financial_companies,
    )


def main() -> None:
    """
    Validate ratio edge cases for the latest
    available year of every company.
    """

    logger = configure_logger()

    conn = get_connection()
    cursor = conn.cursor()

    print("Connected to database.")

    try:

        rows = load_latest_records(cursor)

        (
            roce_anomalies,
            roe_anomalies,
            financial_companies,
        ) = validate_ratios(
            rows,
            logger,
        )

        logger.info("Validation completed successfully.")

        conn.commit()

        print()

        print("=" * 60)
        print("RATIO EDGE CASE VALIDATION COMPLETE")
        print("=" * 60)

        print(f"Companies Checked      : {len(rows)}")

        print(f"Financial Companies   : {financial_companies}")

        print(f"ROCE Anomalies        : {roce_anomalies}")

        print(f"ROE Anomalies         : {roe_anomalies}")

        print()
        print(f"Log File : {LOG_FILE}")
        print(f"CSV File : {SECTOR_NOTES_FILE}")

    except Exception as error:

        conn.rollback()

        logger.exception("Validation failed.")

        print(f"\nERROR: {error}")

        raise

    finally:

        conn.close()

        print()
        print("Database connection closed.")


if __name__ == "__main__":
    main()
