import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "nifty100.db"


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


def load_latest_company_data():
    """
    Load latest financial information for every company.

    Returns
    -------
    pandas.DataFrame
    """

    conn = get_connection()

    # -------------------------------------------------------------------------
    # Financial Ratios
    # -------------------------------------------------------------------------

    financial_ratios = pd.read_sql_query(
        """
        SELECT *
        FROM financial_ratios
        """,
        conn,
    )


    # -------------------------------------------------------------------------
    # Keep only annual records
    # -------------------------------------------------------------------------

    financial_ratios = financial_ratios[financial_ratios["year"] != "TTM"].copy()

    # -------------------------------------------------------------------------
    # Extract numeric year (e.g. "Mar 2024" -> 2024)
    # -------------------------------------------------------------------------

    financial_ratios["year_number"] = (
        financial_ratios["year"].str.extract(r"(\d{4})").astype(int)
    )
    duplicates = financial_ratios[financial_ratios["company_id"] == "TECHM"]

    print("\nTECHM financial ratios:")
    print(
        duplicates[
            [
                "company_id",
                "year",
                "return_on_equity_pct",
            ]
        ].sort_values("year")
    )
    # -------------------------------------------------------------------------
    # Sort so newest year comes last
    # -------------------------------------------------------------------------

    financial_ratios = financial_ratios.sort_values(by=["company_id", "year_number"])

    # -------------------------------------------------------------------------
    # Keep latest annual row for each company
    # -------------------------------------------------------------------------

    financial_ratios = financial_ratios.drop_duplicates(
        subset="company_id", keep="last"
    )
    print("Financial ratio rows:", len(financial_ratios))
    print("Financial ratio companies:", financial_ratios["company_id"].nunique())
    # print("Financial Ratios Rows:", len(financial_ratios))
    # print("Unique Companies:", financial_ratios["company_id"].nunique())

    financial_ratios.drop(
        columns="year_number",
        inplace=True,
    )
    # print("\n========== FINANCIAL RATIOS AFTER FILTERING ==========")
    # print(
    #     financial_ratios[
    #         [
    #             "company_id",
    #             "year",
    #             "revenue_cagr_5yr",
    #             "pat_cagr_5yr",
    #             "eps_cagr_5yr",
    #         ]
    #     ].head(20)
    # )
    # -------------------------------------------------------------------------
    # Market Cap
    # -------------------------------------------------------------------------

    market_cap = pd.read_sql_query(
        """
        SELECT *
        FROM market_cap
        WHERE year = (
            SELECT MAX(year)
            FROM market_cap m2
            WHERE m2.company_id = market_cap.company_id
        )
        """,
        conn,
    )

    # -------------------------------------------------------------------------
    # Profit & Loss
    # -------------------------------------------------------------------------

    profit_loss = pd.read_sql_query(
        """
        SELECT *
        FROM profitandloss
        WHERE year = (
            SELECT MAX(year)
            FROM profitandloss p2
            WHERE p2.company_id = profitandloss.company_id
        )
        """,
        conn,
    )
    # =========================================================================
    # Keep Latest Profit & Loss Year
    # =========================================================================

    profit_loss = profit_loss.copy()

    profit_loss["year_number"] = (
        profit_loss["year"].astype(str).str.extract(r"(\d{4})").astype(float)
    )

    profit_loss = profit_loss.sort_values(by=["company_id", "year_number"])

    profit_loss = profit_loss.drop_duplicates(subset="company_id", keep="last")

    profit_loss.drop(
        columns=["year_number"],
        inplace=True,
    )
    # -------------------------------------------------------------------------
    # Companies
    # -------------------------------------------------------------------------

    companies = pd.read_sql_query(
        """
        SELECT
            id,
            company_name,
            roce_percentage
        FROM companies
        """,
        conn,
    )

    # -------------------------------------------------------------------------
    # Sectors
    # -------------------------------------------------------------------------

    sectors = pd.read_sql_query(
        """
        SELECT
            company_id,
            broad_sector,
            sub_sector
        FROM sectors
        """,
        conn,
    )

    conn.close()

    # =========================================================================
    # Merge Data
    # =========================================================================

    dataframe = financial_ratios.merge(
        companies,
        left_on="company_id",
        right_on="id",
        how="left",
    )
    # print(
    #     dataframe[
    #         [
    #             "company_id",
    #             "company_name",
    #             "roce_percentage"
    #         ]
    #     ].head()
    # )
    dataframe.drop(columns=["id_y"], inplace=True)

    dataframe.rename(
        columns={"id_x": "id"},
        inplace=True,
    )

    dataframe = dataframe.merge(
        sectors,
        on="company_id",
        how="left",
    )
    # print("After sectors:", len(dataframe), dataframe["company_id"].nunique())
    dataframe = dataframe.merge(
        market_cap.drop(columns=["year"]),
        on="company_id",
        how="left",
        suffixes=("", "_market"),
    )
    # print("After market_cap:", len(dataframe), dataframe["company_id"].nunique())
    dataframe = dataframe.merge(
        profit_loss.drop(columns=["year"]),
        on="company_id",
        how="left",
        suffixes=("", "_pl"),
    )
    # print(
    #     dataframe[
    #         [
    #             "company_id",
    #             "cash_from_operations_cr",
    #             "net_profit",
    #         ]
    #     ].head()
    # )
    # -------------------------------------------------------------------------
    # CFO / PAT Ratio
    # -------------------------------------------------------------------------

    dataframe["cfo_pat_ratio"] = np.where(
        dataframe["net_profit"] != 0,
        dataframe["cash_from_operations_cr"] / dataframe["net_profit"],
        np.nan,
    )
    # print(
    #     dataframe[
    #         [
    #             "company_id",
    #             "cash_from_operations_cr",
    #             "net_profit",
    #             "cfo_pat_ratio",
    #         ]
    #     ].head()
    # )

    # -------------------------------------------------------------------------
    # FCF Positive Flag
    # -------------------------------------------------------------------------

    dataframe["fcf_positive_flag"] = (dataframe["free_cash_flow_cr"] > 0).astype(int)

    print("=" * 80)
    print("Latest snapshot")
    print("Rows:", len(dataframe))
    print("Unique companies:", dataframe["company_id"].nunique())

    missing = (
        companies["id"].loc[~companies["id"].isin(dataframe["company_id"])].tolist()
    )

    print("\nMissing companies:")
    print(sorted(missing))
    print("=" * 80)

    print("\nDashboard TECHM:")
    print(
        dataframe.loc[
            dataframe["company_id"] == "TECHM", ["company_id", "return_on_equity_pct"]
        ]
    )
    return dataframe


# =============================================================================
# Historical Company Data Loader
# =============================================================================


def load_historical_company_data():
    """
    Load complete historical financial data for every company.

    Returns
    -------
    pandas.DataFrame
        One row per company-year containing merged financial ratios,
        profit & loss, balance sheet, market cap and sector data.
    """

    conn = get_connection()

    # -------------------------------------------------------------------------
    # Financial Ratios
    # -------------------------------------------------------------------------

    financial_ratios = pd.read_sql_query(
        """
        SELECT *
        FROM financial_ratios
        WHERE year != 'TTM'
        """,
        conn,
    )

    financial_ratios["year_number"] = (
        financial_ratios["year"].astype(str).str.extract(r"(\d{4})").astype(int)
    )
    financial_ratios = financial_ratios.drop_duplicates(
        subset=["company_id", "year"],
        keep="first",
    )
    # -------------------------------------------------------------------------
    # Profit & Loss
    # -------------------------------------------------------------------------

    profit_loss = pd.read_sql_query(
        """
        SELECT *
        FROM profitandloss
        """,
        conn,
    )

    profit_loss["year_number"] = (
        profit_loss["year"].astype(str).str.extract(r"(\d{4})").astype(float)
    )
    profit_loss = profit_loss.drop_duplicates(
        subset=["company_id", "year"],
        keep="first",
    )
    # -------------------------------------------------------------------------
    # Balance Sheet
    # -------------------------------------------------------------------------

    balance_sheet = pd.read_sql_query(
        """
        SELECT *
        FROM balancesheet
        """,
        conn,
    )

    balance_sheet["year_number"] = (
        balance_sheet["year"].astype(str).str.extract(r"(\d{4})").astype(float)
    )
    balance_sheet = balance_sheet.drop_duplicates(
        subset=["company_id", "year"],
        keep="first",
    )
    # -------------------------------------------------------------------------
    # Cash Flow
    # -------------------------------------------------------------------------

    cashflow = pd.read_sql_query(
        """
        SELECT *
        FROM cashflow
        """,
        conn,
    )

    cashflow["year_number"] = (
        cashflow["year"].astype(str).str.extract(r"(\d{4})").astype(float)
    )

    cashflow = cashflow.drop_duplicates(
        subset=["company_id", "year"],
        keep="first",
    )
    # -------------------------------------------------------------------------
    # Market Cap
    # -------------------------------------------------------------------------

    market_cap = pd.read_sql_query(
        """
        SELECT *
        FROM market_cap
        """,
        conn,
    )

    market_cap["year_number"] = (
        market_cap["year"].astype(str).str.extract(r"(\d{4})").astype(float)
    )

    # -------------------------------------------------------------------------
    # Companies
    # -------------------------------------------------------------------------

    companies = pd.read_sql_query(
        """
        SELECT
            id,
            company_name,
            roce_percentage,
            roe_percentage
        FROM companies
        """,
        conn,
    )

    # -------------------------------------------------------------------------
    # Sectors
    # -------------------------------------------------------------------------

    sectors = pd.read_sql_query(
        """
        SELECT
            company_id,
            broad_sector,
            sub_sector
        FROM sectors
        """,
        conn,
    )

    conn.close()

    # -------------------------------------------------------------------------
    # Merge Financial Ratios + Companies
    # -------------------------------------------------------------------------

    dataframe = financial_ratios.merge(
        companies,
        left_on="company_id",
        right_on="id",
        how="left",
    )

    dataframe.drop(columns=["id_y"], inplace=True)

    dataframe.rename(
        columns={"id_x": "id"},
        inplace=True,
    )

    # -------------------------------------------------------------------------
    # Merge Sector
    # -------------------------------------------------------------------------

    dataframe = dataframe.merge(
        sectors,
        on="company_id",
        how="left",
    )

    # -------------------------------------------------------------------------
    # Merge Profit & Loss
    # -------------------------------------------------------------------------

    dataframe = dataframe.merge(
        profit_loss.drop(columns=["id"]),
        on=["company_id", "year"],
        how="left",
        suffixes=("", "_pl"),
    )

    # -------------------------------------------------------------------------
    # Merge Balance Sheet
    # -------------------------------------------------------------------------

    dataframe = dataframe.merge(
        balance_sheet.drop(columns=["id"]),
        on=["company_id", "year"],
        how="left",
        suffixes=("", "_bs"),
    )
    # -------------------------------------------------------------------------
    # Merge Cash Flow
    # -------------------------------------------------------------------------

    dataframe = dataframe.merge(
        cashflow.drop(columns=["id"]),
        on=["company_id", "year"],
        how="left",
        suffixes=("", "_cf"),
    )
    # -------------------------------------------------------------------------
    # Merge Market Cap
    # -------------------------------------------------------------------------

    dataframe = dataframe.merge(
        market_cap.drop(columns=["id", "year"]),
        on=["company_id", "year_number"],
        how="left",
        suffixes=("", "_market"),
    )

    # -------------------------------------------------------------------------
    # Derived Columns
    # -------------------------------------------------------------------------

    dataframe["cfo_pat_ratio"] = np.where(
        dataframe["net_profit"] != 0,
        dataframe["cash_from_operations_cr"] / dataframe["net_profit"],
        np.nan,
    )

    dataframe["fcf_positive_flag"] = (dataframe["free_cash_flow_cr"] > 0).astype(int)

    dataframe.sort_values(
        by=["company_id", "year_number"],
        inplace=True,
    )

    dataframe.reset_index(
        drop=True,
        inplace=True,
    )

    dataframe.drop(
        columns=[
            "year_number_pl",
            "year_number_bs",
            "year_number_cf",
        ],
        inplace=True,
        errors="ignore",
    )

    return dataframe
