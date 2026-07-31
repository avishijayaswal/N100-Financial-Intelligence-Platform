"""
Preset Screeners for the N100 Financial Intelligence Platform.

Sprint 3  Day 16

This module provides predefined stock screeners built on top of the
core screener engine. Each preset creates a temporary screener
configuration and delegates the filtering logic to engine.py.

Implemented Presets
-------------------
1. Quality Compounder
2. Value Pick
3. Growth Accelerator
4. Dividend Champion
5. Debt-Free Blue Chip

Turnaround Watch is intentionally implemented later because it
requires historical calculations (Revenue CAGR 3Y and Debt-to-Equity
trend) that are not available in the latest company snapshot.
"""

from src.screener.engine import (
    create_config,
    load_preset,
    run_screener,
)

# =============================================================================
# Quality Compounder
# =============================================================================


def quality_compounder():
    """
    Quality Compounder Screener

    Criteria
    --------
    ROE >= 15%
    Debt-to-Equity <= 1
    Free Cash Flow >= 0
    Revenue CAGR 5Y >= 10%

    Returns
    -------
    pandas.DataFrame
    """

    config = create_config(load_preset("quality_compounder"))

    return run_screener(config)


# =============================================================================
# Value Pick
# =============================================================================


def value_pick():
    """
    Value Pick Screener

    Criteria
    --------
    PE Ratio <= 20
    PB Ratio <= 3
    Debt-to-Equity <= 2
    Dividend Yield >= 1%

    Returns
    -------
    pandas.DataFrame
    """

    config = create_config(load_preset("value_pick"))

    return run_screener(config)


# =============================================================================
# Growth Accelerator
# =============================================================================


def growth_accelerator():
    """
    Growth Accelerator Screener

    Criteria
    --------
    PAT CAGR 5Y >= 20%
    Revenue CAGR 5Y >= 15%
    Debt-to-Equity <= 2

    Returns
    -------
    pandas.DataFrame
    """

    config = create_config(load_preset("growth_accelerator"))

    return run_screener(config)


# =============================================================================
# Dividend Champion
# =============================================================================


def dividend_champion():
    """
    Dividend Champion Screener

    Criteria
    --------
    Dividend Yield >= 2%
    Dividend Payout <= 80%
    Free Cash Flow >= 0

    Returns
    -------
    pandas.DataFrame
    """

    config = create_config(load_preset("dividend_champion"))

    return run_screener(config)


# =============================================================================
# Debt-Free Blue Chip
# =============================================================================


def debt_free_blue_chip():
    """
    Debt-Free Blue Chip Screener

    Criteria
    --------
    Debt-to-Equity = 0
    ROE >= 12%
    Sales >= 5000 Crore

    Notes
    -----
    The screener engine currently supports maximum D/E filtering,
    but not exact equality. Therefore, after applying the engine
    filters we retain only companies with D/E exactly equal to zero.

    Returns
    -------
    pandas.DataFrame
    """

    config = create_config(load_preset("debt_free_blue_chip"))

    dataframe = run_screener(config)

    dataframe = dataframe[dataframe["total_debt_cr"] == 0].reset_index(drop=True)

    return dataframe


# =============================================================================
# Momentum
# =============================================================================


def momentum():
    """
    Momentum Screener

    Criteria
    --------
    Revenue CAGR 5Y >= 15%

    Returns
    -------
    pandas.DataFrame
    """

    config = create_config(load_preset("momentum"))

    return run_screener(config)


# =============================================================================
# Preset Registry
# =============================================================================

PRESET_SCREENERS = {
    "quality_compounder": quality_compounder,
    "value_pick": value_pick,
    "growth_accelerator": growth_accelerator,
    "dividend_champion": dividend_champion,
    "debt_free_blue_chip": debt_free_blue_chip,
    "momentum": momentum,
}

if __name__ == "__main__":

    for name, screener in PRESET_SCREENERS.items():

        print("=" * 70)
        print(name)
        print("=" * 70)

        try:
            dataframe = screener()

            print(f"Companies Found : {len(dataframe)}")

            if not dataframe.empty:
                print(
                    dataframe[
                        [
                            "company_id",
                            "company_name",
                            "return_on_equity_pct",
                            "debt_to_equity",
                            "free_cash_flow_cr",
                        ]
                    ].head(10)
                )

        except NotImplementedError as error:
            print(error)

        print()
