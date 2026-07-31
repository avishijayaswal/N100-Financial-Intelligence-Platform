"""
===============================================================================
N100 FINANCIAL INTELLIGENCE PLATFORM
Sprint 5 - Day 32
Capital Allocation Report
===============================================================================

Purpose
-------
1. Validate capital_allocation.csv against historical financial data.
2. Detect duplicate company-year records.
3. Detect missing company-year records.
4. Generate latest-year capital allocation distribution.
5. Generate year-over-year pattern change report.
6. Print validation summary.

Author : N100 Financial Intelligence Platform
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.utils.data_loader import load_historical_company_data

# =============================================================================
# Paths
# =============================================================================

PROJECT_ROOT = Path(".")

OUTPUT_DIR = PROJECT_ROOT / "output"

CAPITAL_ALLOCATION_FILE = OUTPUT_DIR / "capital_allocation.csv"

PATTERN_CHANGES_FILE = OUTPUT_DIR / "pattern_changes.csv"


# =============================================================================
# Load Capital Allocation
# =============================================================================


def load_capital_allocation() -> pd.DataFrame:
    """
    Load generated capital allocation data.

    Returns
    -------
    pd.DataFrame
    """

    if not CAPITAL_ALLOCATION_FILE.exists():

        raise FileNotFoundError(
            f"Capital allocation file not found:\n{CAPITAL_ALLOCATION_FILE}"
        )

    dataframe = pd.read_csv(CAPITAL_ALLOCATION_FILE)

    dataframe["company_id"] = dataframe["company_id"].astype(str)

    dataframe["year"] = dataframe["year"].astype(str)

    return dataframe


# =============================================================================
# Load Historical Data
# =============================================================================


def load_historical_data() -> pd.DataFrame:
    """
    Load historical company financial data using the
    project's single source of truth.

    Returns
    -------
    pd.DataFrame
    """

    dataframe = load_historical_company_data()

    dataframe["company_id"] = dataframe["company_id"].astype(str)

    dataframe["year"] = dataframe["year"].astype(str)

    return dataframe


# =============================================================================
# Duplicate Validation
# =============================================================================


def find_duplicate_company_years(
    capital_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Find duplicate company-year combinations.

    Returns
    -------
    DataFrame containing duplicate rows.
    """

    duplicates = capital_df[
        capital_df.duplicated(
            subset=["company_id", "year"],
            keep=False,
        )
    ].copy()

    duplicates = duplicates.sort_values(["company_id", "year"])

    return duplicates


# =============================================================================
# Missing Company-Year Validation
# =============================================================================


def validate_company_year_combinations(
    historical_df: pd.DataFrame,
    capital_df: pd.DataFrame,
):
    """
    Compare company-year combinations.

    Returns
    -------
    expected
    actual
    missing
    extra
    """

    expected = set(
        zip(
            historical_df["company_id"],
            historical_df["year"],
        )
    )

    actual = set(
        zip(
            capital_df["company_id"],
            capital_df["year"],
        )
    )

    missing = expected - actual

    extra = actual - expected

    return expected, actual, missing, extra


# =============================================================================
# Latest Year
# =============================================================================


def get_latest_year(
    historical_df: pd.DataFrame,
) -> str:
    """
    Determine latest financial year using year_number.

    Returns
    -------
    str
    """

    latest_row = historical_df.loc[historical_df["year_number"].idxmax()]

    return str(latest_row.loc["year"])


# =============================================================================
# Latest Year Capital Allocation
# =============================================================================


def latest_year_patterns(
    capital_df: pd.DataFrame,
    latest_year: str,
) -> pd.DataFrame:
    """
    Filter latest year's capital allocation records.

    Duplicate company-year rows are removed by
    keeping the last occurrence.

    Returns
    -------
    pd.DataFrame
    """

    dataframe = capital_df[capital_df["year"] == latest_year].copy()

    dataframe = dataframe.drop_duplicates(
        subset=["company_id"],
        keep="last",
    )

    dataframe = dataframe.sort_values("company_id")

    return dataframe


# =============================================================================
# Pattern Distribution
# =============================================================================


def generate_distribution_summary(
    latest_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate latest-year pattern distribution.

    Returns
    -------
    pd.DataFrame
    """

    distribution = (
        latest_df["pattern_label"]
        .value_counts()
        .rename_axis("pattern_label")
        .reset_index(name="company_count")
        .sort_values(
            "company_count",
            ascending=False,
        )
        .reset_index(drop=True)
    )

    return distribution


# =============================================================================
# Pretty Console Output
# =============================================================================


def print_distribution(
    distribution: pd.DataFrame,
) -> None:
    """
    Print pattern distribution.
    """

    print("\nPattern Distribution")
    print("-" * 45)

    for _, row in distribution.iterrows():

        print(f"{row['pattern_label']:<30}" f"{row['company_count']:>5}")

    print("-" * 45)


# =============================================================================
# Pattern Changes
# =============================================================================


def generate_pattern_changes(
    capital_df: pd.DataFrame,
    historical_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Detect companies whose capital allocation pattern
    changed compared to the previous available year.

    Returns
    -------
    pd.DataFrame
    """

    # ------------------------------------------------------------
    # Keep only valid historical company-year combinations
    # ------------------------------------------------------------

    valid_pairs = set(
        zip(
            historical_df["company_id"],
            historical_df["year"],
        )
    )

    dataframe = capital_df.copy()

    dataframe = dataframe[
        dataframe.apply(
            lambda row: (row["company_id"], row["year"]) in valid_pairs,
            axis=1,
        )
    ]

    # ------------------------------------------------------------
    # Remove duplicate company-year rows
    # ------------------------------------------------------------

    dataframe = dataframe.drop_duplicates(
        subset=["company_id", "year"],
        keep="last",
    )

    # ------------------------------------------------------------
    # Attach year_number for proper chronological sorting
    # ------------------------------------------------------------

    year_lookup = historical_df[
        [
            "company_id",
            "year",
            "year_number",
        ]
    ].drop_duplicates()

    dataframe = dataframe.merge(
        year_lookup,
        on=["company_id", "year"],
        how="left",
    )

    dataframe = dataframe.sort_values(
        [
            "company_id",
            "year_number",
        ]
    )

    changes = []

    # ------------------------------------------------------------
    # Compare each year with previous year
    # ------------------------------------------------------------

    for company_id, group in dataframe.groupby("company_id"):

        group = group.reset_index(drop=True)

        for i in range(1, len(group)):

            previous = group.iloc[i - 1]
            current = group.iloc[i]

            if previous["pattern_label"] != current["pattern_label"]:

                changes.append(
                    {
                        "company_id": company_id,
                        "previous_year": previous["year"],
                        "previous_pattern": previous["pattern_label"],
                        "current_year": current["year"],
                        "current_pattern": current["pattern_label"],
                    }
                )

    changes_df = pd.DataFrame(changes)

    return changes_df


# =============================================================================
# Save Pattern Changes
# =============================================================================


def save_pattern_changes(
    dataframe: pd.DataFrame,
) -> None:
    """
    Save pattern changes CSV.
    """

    dataframe.to_csv(
        PATTERN_CHANGES_FILE,
        index=False,
    )


# =============================================================================
# Console Summary
# =============================================================================


def print_summary(
    historical_df: pd.DataFrame,
    capital_df: pd.DataFrame,
    duplicates: pd.DataFrame,
    missing,
    extra,
    distribution: pd.DataFrame,
    changes_df: pd.DataFrame,
    latest_year: str,
) -> None:
    """
    Print validation summary.
    """

    print("\n" + "=" * 70)
    print("CAPITAL ALLOCATION REPORT")
    print("=" * 70)

    print(f"Historical Rows Expected : {len(historical_df)}")

    print(f"Capital Allocation Rows  : {len(capital_df)}")

    print(f"Companies                : " f"{historical_df['company_id'].nunique()}")

    print(f"Latest Year              : {latest_year}")

    print()

    print(f"Duplicate Company-Year Rows : " f"{len(duplicates)}")

    print(f"Missing Company-Year Rows   : " f"{len(missing)}")

    print(f"Extra Company-Year Rows     : " f"{len(extra)}")

    print_distribution(distribution)

    print()

    print(f"Pattern Changes Detected : " f"{len(changes_df)}")

    print()

    print("Generated Files")

    print("----------------------------")

    print(PATTERN_CHANGES_FILE)

    print("=" * 70)


# =============================================================================
# Main
# =============================================================================


def main():
    """
    Execute Capital Allocation Report.
    """

    print("\nLoading historical data...")

    historical_df = load_historical_data()

    print("Loading capital allocation...")

    capital_df = load_capital_allocation()

    print("Running validation...")

    duplicates = find_duplicate_company_years(capital_df)

    (
        _expected,
        _actual,
        missing,
        extra,
    ) = validate_company_year_combinations(
        historical_df,
        capital_df,
    )

    latest_year = get_latest_year(
        historical_df,
    )

    latest_df = latest_year_patterns(
        capital_df,
        latest_year,
    )

    distribution = generate_distribution_summary(
        latest_df,
    )

    print("Generating pattern changes...")

    changes_df = generate_pattern_changes(
        capital_df,
        historical_df,
    )

    save_pattern_changes(
        changes_df,
    )

    print_summary(
        historical_df,
        capital_df,
        duplicates,
        missing,
        extra,
        distribution,
        changes_df,
        latest_year,
    )

    print("\nDone.")


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    main()
