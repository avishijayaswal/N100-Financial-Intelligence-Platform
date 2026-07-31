"""
Filter Engine for the N100 Financial Intelligence Platform.

Sprint 3  Day 15

This module provides the core stock screener engine.

Features
--------
- Load screener configuration from YAML.
- Load latest financial data from SQLite.
- Merge required datasets into one DataFrame.
- Apply configurable threshold filters.
- Handle Financial sector Debt-to-Equity exemption.
- Handle Debt Free companies for Interest Coverage.
- Return filtered results sorted by Composite Quality Score.
"""

import sqlite3
from copy import deepcopy
from pathlib import Path

import yaml

from src.screener.composite_score import (
    calculate_composite_quality_score,
)
from src.screener.export import (
    export_screeners,
)
from src.utils.data_loader import load_latest_company_data

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "nifty100.db"

CONFIG_PATH = PROJECT_ROOT / "config" / "screener_config.yaml"


# =============================================================================
# Configuration Loader
# =============================================================================


def load_config():
    """
    Load screener configuration.

    Returns
    -------
    dict
        YAML configuration dictionary.
    """

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def load_preset(preset_name):
    """
    Load a preset screener configuration from YAML.

    Parameters
    ----------
    preset_name : str
        Name of the preset defined in screener_config.yaml.

    Returns
    -------
    dict
        Dictionary containing threshold overrides.
    """

    config = load_config()

    try:
        return config["presets"][preset_name]
    except KeyError as error:
        raise KeyError(
            f"Preset '{preset_name}' not found in screener_config.yaml."
        ) from error


def create_config(overrides):
    """
    Create a temporary screener configuration.

    This function loads the default YAML configuration and
    applies temporary threshold overrides for preset screeners.
    The original YAML file is never modified.

    Parameters
    ----------
    overrides : dict
        Dictionary mapping filter names to threshold values.

    Returns
    -------
    dict
        Updated screener configuration.
    """

    config = deepcopy(load_config())

    for filter_name, threshold in overrides.items():

        if filter_name not in config["filters"]:
            raise KeyError(f"Unknown filter: {filter_name}")

        config["filters"][filter_name]["enabled"] = True
        config["filters"][filter_name]["value"] = threshold

    return config


# =============================================================================
# Database Connection
# =============================================================================


def get_connection():
    """
    Create SQLite connection.

    Returns
    -------
    sqlite3.Connection
    """

    return sqlite3.connect(DATABASE_PATH)


# =============================================================================
# Latest Snapshot Loader
# =============================================================================

# def load_latest_company_data():
#     """
#     Load latest financial information for every company.

#     Returns
#     -------
#     pandas.DataFrame
#     """

#     conn = get_connection()

#     # -------------------------------------------------------------------------
#     # Financial Ratios
#     # -------------------------------------------------------------------------

#     financial_ratios = pd.read_sql_query(
#         """
#         SELECT *
#         FROM financial_ratios
#         """,
#         conn,
#     )

#     duplicate_summary = (
#         financial_ratios
#         .groupby(["company_id", "year"])
#         .size()
#         .reset_index(name="count")
#     )

#     # -------------------------------------------------------------------------
#     # Keep only annual records
#     # -------------------------------------------------------------------------

#     financial_ratios = financial_ratios[
#         financial_ratios["year"] != "TTM"
#     ].copy()

#     # -------------------------------------------------------------------------
#     # Extract numeric year (e.g. "Mar 2024" -> 2024)
#     # -------------------------------------------------------------------------

#     financial_ratios["year_number"] = (
#         financial_ratios["year"]
#         .str.extract(r"(\d{4})")
#         .astype(int)
#     )

#     # -------------------------------------------------------------------------
#     # Sort so newest year comes last
#     # -------------------------------------------------------------------------

#     financial_ratios = financial_ratios.sort_values(
#         by=["company_id", "year_number"]
#     )

#     # -------------------------------------------------------------------------
#     # Keep latest annual row for each company
#     # -------------------------------------------------------------------------

#     financial_ratios = financial_ratios.drop_duplicates(
#         subset="company_id",
#         keep="last"
#     )
#     print("Financial Ratios Rows:", len(financial_ratios))
#     print("Unique Companies:", financial_ratios["company_id"].nunique())

#     financial_ratios.drop(
#         columns="year_number",
#         inplace=True,
#     )
#     #print("\n========== FINANCIAL RATIOS AFTER FILTERING ==========")
#     print(
#         financial_ratios[
#             [
#                 "company_id",
#                 "year",
#                 "revenue_cagr_5yr",
#                 "pat_cagr_5yr",
#                 "eps_cagr_5yr",
#             ]
#         ].head(20)
#     )
#     # -------------------------------------------------------------------------
#     # Market Cap
#     # -------------------------------------------------------------------------

#     market_cap = pd.read_sql_query(
#         """
#         SELECT *
#         FROM market_cap
#         WHERE year = (
#             SELECT MAX(year)
#             FROM market_cap m2
#             WHERE m2.company_id = market_cap.company_id
#         )
#         """,
#         conn,
#     )

#     # -------------------------------------------------------------------------
#     # Profit & Loss
#     # -------------------------------------------------------------------------

#     profit_loss = pd.read_sql_query(
#         """
#         SELECT *
#         FROM profitandloss
#         WHERE year = (
#             SELECT MAX(year)
#             FROM profitandloss p2
#             WHERE p2.company_id = profitandloss.company_id
#         )
#         """,
#         conn,
#     )
#     # =========================================================================
#     # Keep Latest Profit & Loss Year
#     # =========================================================================

#     profit_loss = profit_loss.copy()

#     profit_loss["year_number"] = (
#         profit_loss["year"]
#         .astype(str)
#         .str.extract(r"(\d{4})")
#         .astype(float)
#     )

#     profit_loss = profit_loss.sort_values(
#         by=["company_id", "year_number"]
#     )

#     profit_loss = profit_loss.drop_duplicates(
#         subset="company_id",
#         keep="last"
#     )

#     profit_loss.drop(
#         columns=["year_number"],
#         inplace=True,
#     )
#     # -------------------------------------------------------------------------
#     # Companies
#     # -------------------------------------------------------------------------

#     companies = pd.read_sql_query(
#         """
#         SELECT
#             id,
#             company_name,
#             roce_percentage
#         FROM companies
#         """,
#         conn,
#     )

#     # -------------------------------------------------------------------------
#     # Sectors
#     # -------------------------------------------------------------------------

#     sectors = pd.read_sql_query(
#         """
#         SELECT
#             company_id,
#             broad_sector,
#             sub_sector
#         FROM sectors
#         """,
#         conn,
#     )

#     conn.close()

#    # =========================================================================
#     # Merge Data
#     # =========================================================================

#     dataframe = financial_ratios.merge(
#         companies,
#         left_on="company_id",
#         right_on="id",
#         how="left",
#     )
#     print(
#         dataframe[
#             [
#                 "company_id",
#                 "company_name",
#                 "roce_percentage"
#             ]
#         ].head()
#     )
#     dataframe.drop(columns=["id_y"], inplace=True)

#     dataframe.rename(
#         columns={
#             "id_x": "id"
#         },
#         inplace=True,
#     )

#     dataframe = dataframe.merge(
#         sectors,
#         on="company_id",
#         how="left",
#     )
#     #print("After sectors:", len(dataframe), dataframe["company_id"].nunique())
#     dataframe = dataframe.merge(
#         market_cap.drop(columns=["year"]),
#         on="company_id",
#         how="left",
#         suffixes=("", "_market"),
#     )
#     #print("After market_cap:", len(dataframe), dataframe["company_id"].nunique())
#     dataframe = dataframe.merge(
#         profit_loss.drop(columns=["year"]),
#         on="company_id",
#         how="left",
#         suffixes=("", "_pl"),
#     )
#     print(
#         dataframe[
#             [
#                 "company_id",
#                 "cash_from_operations_cr",
#                 "net_profit",
#             ]
#         ].head()
#     )
# # -------------------------------------------------------------------------
# # CFO / PAT Ratio
# # -------------------------------------------------------------------------

#     dataframe["cfo_pat_ratio"] = np.where(
#         dataframe["net_profit"] != 0,
#         dataframe["cash_from_operations_cr"] / dataframe["net_profit"],
#         np.nan,
#     )
#     print(
#         dataframe[
#             [
#                 "company_id",
#                 "cash_from_operations_cr",
#                 "net_profit",
#                 "cfo_pat_ratio",
#             ]
#         ].head()
#     )

# # -------------------------------------------------------------------------
# # FCF Positive Flag
# # -------------------------------------------------------------------------

#     dataframe["fcf_positive_flag"] = (
#         dataframe["free_cash_flow_cr"] > 0
#     ).astype(int)

#     print(
#         dataframe[
#             [
#                 "company_id",
#                 "free_cash_flow_cr",
#                 "fcf_positive_flag",
#             ]
#         ].head(10)
#     )

#     return dataframe
# =============================================================================
# Helper Functions
# =============================================================================


def is_filter_enabled(config, filter_name):
    """
    Check whether a filter is enabled.
    """

    return config["filters"][filter_name]["enabled"]


def get_threshold(config, filter_name):
    """
    Get threshold value from configuration.
    """

    return config["filters"][filter_name]["value"]


def financial_sector_mask(dataframe):
    """
    Identify Financial sector companies.
    """

    return (
        dataframe["broad_sector"]
        .fillna("")
        .str.lower()
        .str.strip()
        .str.startswith("financial")
    )


def debt_free_mask(dataframe):
    """
    Identify Debt Free companies.

    Companies with zero total debt are treated as
    having infinite Interest Coverage.
    """

    return dataframe["total_debt_cr"].fillna(0) == 0


# =============================================================================
# Filter Functions
# =============================================================================


def apply_roe_filter(dataframe, config):
    """
    Apply minimum Return on Equity filter.
    """

    if not is_filter_enabled(config, "roe_min"):
        return dataframe

    threshold = get_threshold(config, "roe_min")

    return dataframe[dataframe["return_on_equity_pct"] >= threshold]


def apply_debt_to_equity_filter(dataframe, config):
    """
    Apply Debt-to-Equity filter.

    Business Rule
    -------------
    Financial companies are exempt from the D/E filter.
    """

    if not is_filter_enabled(config, "debt_to_equity_max"):
        return dataframe

    threshold = get_threshold(config, "debt_to_equity_max")

    financial_mask = financial_sector_mask(dataframe)

    return dataframe[financial_mask | (dataframe["debt_to_equity"] <= threshold)]


def apply_free_cash_flow_filter(dataframe, config):
    """
    Apply Free Cash Flow filter.
    """

    if not is_filter_enabled(config, "free_cash_flow_min"):
        return dataframe

    threshold = get_threshold(config, "free_cash_flow_min")

    return dataframe[dataframe["free_cash_flow_cr"] >= threshold]


def apply_revenue_cagr_filter(dataframe, config):
    """
    Apply Revenue CAGR filter.
    """

    if not is_filter_enabled(config, "revenue_cagr_5yr_min"):
        return dataframe

    threshold = get_threshold(config, "revenue_cagr_5yr_min")

    return dataframe[dataframe["revenue_cagr_5yr"] >= threshold]


def apply_pat_cagr_filter(dataframe, config):
    """
    Apply PAT CAGR filter.
    """

    if not is_filter_enabled(config, "pat_cagr_5yr_min"):
        return dataframe

    threshold = get_threshold(config, "pat_cagr_5yr_min")

    return dataframe[dataframe["pat_cagr_5yr"] >= threshold]


def apply_operating_margin_filter(dataframe, config):
    """
    Apply Operating Profit Margin filter.
    """

    if not is_filter_enabled(config, "operating_profit_margin_min"):
        return dataframe

    threshold = get_threshold(config, "operating_profit_margin_min")

    return dataframe[dataframe["operating_profit_margin_pct"] >= threshold]


def apply_pe_filter(dataframe, config):
    """
    Apply PE Ratio filter.
    """

    if not is_filter_enabled(config, "pe_ratio_max"):
        return dataframe

    threshold = get_threshold(config, "pe_ratio_max")

    return dataframe[dataframe["pe_ratio"] <= threshold]


def apply_pb_filter(dataframe, config):
    """
    Apply PB Ratio filter.
    """

    if not is_filter_enabled(config, "pb_ratio_max"):
        return dataframe

    threshold = get_threshold(config, "pb_ratio_max")

    return dataframe[dataframe["pb_ratio"] <= threshold]


def apply_dividend_yield_filter(dataframe, config):
    """
    Apply Dividend Yield filter.
    """

    if not is_filter_enabled(config, "dividend_yield_min"):
        return dataframe

    threshold = get_threshold(config, "dividend_yield_min")

    return dataframe[dataframe["dividend_yield_pct"] >= threshold]


def apply_dividend_payout_filter(dataframe, config):
    """
    Apply maximum Dividend Payout filter.

    Companies with dividend payout less than or equal to
    the configured threshold are retained.
    """

    if not is_filter_enabled(config, "dividend_payout_max"):
        return dataframe

    threshold = get_threshold(config, "dividend_payout_max")

    return dataframe[dataframe["dividend_payout"] <= threshold]


def apply_interest_coverage_filter(dataframe, config):
    """
    Apply Interest Coverage filter.

    Debt-free companies always pass.
    """

    if not is_filter_enabled(config, "interest_coverage_min"):
        return dataframe

    threshold = get_threshold(config, "interest_coverage_min")

    debt_free = debt_free_mask(dataframe)

    return dataframe[debt_free | (dataframe["interest_coverage"] >= threshold)]


def apply_market_cap_filter(dataframe, config):
    """
    Apply Market Capitalization filter.
    """

    if not is_filter_enabled(config, "market_cap_min"):
        return dataframe

    threshold = get_threshold(config, "market_cap_min")

    return dataframe[dataframe["market_cap_crore"] >= threshold]


def apply_net_profit_filter(dataframe, config):
    """
    Apply Net Profit filter.
    """

    if not is_filter_enabled(config, "net_profit_min"):
        return dataframe

    threshold = get_threshold(config, "net_profit_min")

    return dataframe[dataframe["net_profit"] >= threshold]


def apply_eps_cagr_filter(dataframe, config):
    """
    Apply EPS CAGR filter.
    """

    if not is_filter_enabled(config, "eps_cagr_5yr_min"):
        return dataframe

    threshold = get_threshold(config, "eps_cagr_5yr_min")

    return dataframe[dataframe["eps_cagr_5yr"] >= threshold]


def apply_asset_turnover_filter(dataframe, config):
    """
    Apply Asset Turnover filter.
    """

    if not is_filter_enabled(config, "asset_turnover_min"):
        return dataframe

    threshold = get_threshold(config, "asset_turnover_min")

    return dataframe[dataframe["asset_turnover"] >= threshold]


def apply_sales_filter(dataframe, config):
    """
    Apply Sales filter.
    """

    if not is_filter_enabled(config, "sales_min"):
        return dataframe

    threshold = get_threshold(config, "sales_min")

    return dataframe[dataframe["sales"] >= threshold]


# =============================================================================
# Master Filter Engine
# =============================================================================


def apply_filters(dataframe, config):
    """
    Apply all enabled screener filters sequentially.

    Parameters
    ----------
    dataframe : pandas.DataFrame
        Latest company financial data.

    config : dict
        Screener configuration.

    Returns
    -------
    pandas.DataFrame
    """

    dataframe = apply_roe_filter(dataframe, config)

    dataframe = apply_debt_to_equity_filter(dataframe, config)

    dataframe = apply_free_cash_flow_filter(dataframe, config)

    dataframe = apply_revenue_cagr_filter(dataframe, config)

    dataframe = apply_pat_cagr_filter(dataframe, config)

    dataframe = apply_operating_margin_filter(dataframe, config)

    dataframe = apply_pe_filter(dataframe, config)

    dataframe = apply_pb_filter(dataframe, config)

    dataframe = apply_dividend_yield_filter(dataframe, config)

    dataframe = apply_dividend_payout_filter(dataframe, config)

    dataframe = apply_interest_coverage_filter(dataframe, config)

    dataframe = apply_market_cap_filter(dataframe, config)

    dataframe = apply_net_profit_filter(dataframe, config)

    dataframe = apply_eps_cagr_filter(dataframe, config)

    dataframe = apply_asset_turnover_filter(dataframe, config)

    dataframe = apply_sales_filter(dataframe, config)

    return dataframe


# =============================================================================
# Screener Engine
# =============================================================================


def run_screener(config=None):
    """
    Execute the screener engine.

    Returns
    -------
    pandas.DataFrame
        Filtered companies.
    """

    if config is None:
        config = load_config()

    dataframe = load_latest_company_data()

    dataframe = apply_filters(
        dataframe,
        config,
    )
    # -------------------------------------------------------------------------
    # Day 17 Composite Score
    # -------------------------------------------------------------------------

    dataframe = calculate_composite_quality_score(dataframe)

    # -------------------------------------------------------------------------
    # Sort Results
    # -------------------------------------------------------------------------

    dataframe = dataframe.sort_values(
        by="composite_quality_score",
        ascending=False,
    )

    dataframe.reset_index(
        drop=True,
        inplace=True,
    )

    return dataframe


# =============================================================================
# Demo
# =============================================================================


if __name__ == "__main__":

    from src.screener.presets import PRESET_SCREENERS

    print("=" * 70)
    print("N100 FINANCIAL INTELLIGENCE PLATFORM")
    print("Sprint 3 - Day 17")
    print("Preset Screener Export")
    print("=" * 70)

    screener_results = {}

    for preset_name, screener in PRESET_SCREENERS.items():

        print(f"\nRunning {preset_name}...")

        result = screener()

        screener_results[preset_name] = result

        print(f"Companies Found: {len(result)}")

    export_screeners(
        screener_results,
        load_config()["presets"],
    )

    print("\nDone!")
