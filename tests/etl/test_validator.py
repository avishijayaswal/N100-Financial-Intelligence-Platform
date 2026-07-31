import pandas as pd

from src.etl.validator import DataValidator

# =====================================================
# DQ-01 Company ID Uniqueness
# =====================================================


def test_dq01_duplicate_company_id():

    validator = DataValidator()

    companies = pd.DataFrame({"id": [1, 2, 2]})

    validator.check_dq01_company_id_uniqueness(companies)

    assert len(validator.violations) == 2
    assert validator.violations[0]["rule_id"] == "DQ-01"


def test_dq01_unique_company_id():

    validator = DataValidator()

    companies = pd.DataFrame({"id": [1, 2, 3]})

    validator.check_dq01_company_id_uniqueness(companies)

    assert validator.violations == []


# =====================================================
# DQ-02 Company-Year Uniqueness
# =====================================================


def test_dq02_duplicate_company_year():

    validator = DataValidator()

    pnl = pd.DataFrame({"company_id": [1, 1], "year": [2023, 2023]})

    validator.check_dq02_company_year_uniqueness(
        pnl,
        "profitandloss",
    )

    assert len(validator.violations) == 2
    assert validator.violations[0]["rule_id"] == "DQ-02"


def test_dq02_unique_company_year():

    validator = DataValidator()

    pnl = pd.DataFrame({"company_id": [1, 1], "year": [2022, 2023]})

    validator.check_dq02_company_year_uniqueness(
        pnl,
        "profitandloss",
    )

    assert validator.violations == []


# =====================================================
# DQ-03 Foreign Key Integrity
# =====================================================


def test_dq03_invalid_foreign_key():

    validator = DataValidator()

    companies = pd.DataFrame({"id": [1, 2]})

    pnl = pd.DataFrame({"company_id": [1, 99]})

    validator.check_dq03_foreign_key_integrity(
        companies,
        pnl,
        "profitandloss",
    )

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-03"


def test_dq03_valid_foreign_key():

    validator = DataValidator()

    companies = pd.DataFrame({"id": [1, 2]})

    pnl = pd.DataFrame({"company_id": [1, 2]})

    validator.check_dq03_foreign_key_integrity(
        companies,
        pnl,
        "profitandloss",
    )

    assert validator.violations == []


# =====================================================
# DQ-04 Balance Sheet Check
# =====================================================


def test_dq04_balance_sheet_violation():

    validator = DataValidator()

    bs = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "total_assets": [1000],
            "total_liabilities": [900],
        }
    )

    validator.check_dq04_balance_sheet(bs)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-04"


def test_dq04_balance_sheet_ok():

    validator = DataValidator()

    bs = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "total_assets": [1000],
            "total_liabilities": [995],
        }
    )

    validator.check_dq04_balance_sheet(bs)

    assert validator.violations == []


# =====================================================
# DQ-05 OPM Cross Check
# =====================================================


def test_dq05_opm_mismatch():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "sales": [1000],
            "operating_profit": [200],
            "opm_percentage": [30],
        }
    )

    validator.check_dq05_opm_cross_check(pnl)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-05"


def test_dq05_opm_ok():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "sales": [1000],
            "operating_profit": [200],
            "opm_percentage": [20],
        }
    )

    validator.check_dq05_opm_cross_check(pnl)

    assert validator.violations == []


# =====================================================
# DQ-06 Positive Sales
# =====================================================


def test_dq06_negative_sales():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "sales": [-10],
        }
    )

    validator.check_dq06_positive_sales(pnl)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-06"


def test_dq06_positive_sales():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "sales": [500],
        }
    )

    validator.check_dq06_positive_sales(pnl)

    assert validator.violations == []


# =====================================================
# DQ-07 Profit Consistency
# =====================================================


def test_dq07_profit_consistency_violation():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "profit_before_tax": [100],
            "net_profit": [120],
        }
    )

    validator.check_dq07_profit_consistency(pnl)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-07"


def test_dq07_profit_consistency_ok():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "profit_before_tax": [150],
            "net_profit": [100],
        }
    )

    validator.check_dq07_profit_consistency(pnl)

    assert validator.violations == []


# =====================================================
# DQ-08 EPS Check
# =====================================================


def test_dq08_extreme_eps():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "eps": [-1500],
        }
    )

    validator.check_dq08_eps(pnl)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-08"


def test_dq08_normal_eps():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {
            "company_id": [1],
            "year": [2024],
            "eps": [25],
        }
    )

    validator.check_dq08_eps(pnl)

    assert validator.violations == []


# =====================================================
# DQ-09
# =====================================================


def test_dq09_invalid_dividend_payout():

    validator = DataValidator()

    pnl = pd.DataFrame(
        {"company_id": ["TCS"], "year": [2024], "dividend_payout": [250]}
    )

    validator.check_dq09_dividend(pnl)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-09"


# =====================================================
# DQ-10
# =====================================================


def test_dq10_cashflow_mismatch():

    validator = DataValidator()

    cf = pd.DataFrame(
        {
            "company_id": ["TCS"],
            "year": [2024],
            "operating_activity": [100],
            "investing_activity": [-50],
            "financing_activity": [-20],
            "net_cash_flow": [100],
        }
    )

    validator.check_dq10_cashflow_balance(cf)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-10"


# =====================================================
# DQ-11
# =====================================================


def test_dq11_missing_ratios():

    validator = DataValidator()

    ratios = pd.DataFrame({"roe": [10, None], "de": [1, 2]})

    validator.check_dq11_missing_ratios(ratios)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-11"


# =====================================================
# DQ-12
# =====================================================


def test_dq12_negative_market_cap():

    validator = DataValidator()

    market = pd.DataFrame(
        {"company_id": ["TCS"], "year": [2024], "market_cap_crore": [-100]}
    )

    validator.check_dq12_market_cap(market)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-12"


# =====================================================
# DQ-13
# =====================================================


def test_dq13_extreme_roe():

    validator = DataValidator()

    companies = pd.DataFrame({"id": ["TCS"], "roe_percentage": [150]})

    validator.check_dq13_roe(companies)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-13"


# =====================================================
# DQ-14
# =====================================================


def test_dq14_negative_debt():

    validator = DataValidator()

    ratios = pd.DataFrame({"company_id": ["TCS"], "total_debt_cr": [-10]})

    validator.check_dq14_debt(ratios)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-14"


# =====================================================
# DQ-15
# =====================================================


def test_dq15_invalid_stock_prices():

    validator = DataValidator()

    stock = pd.DataFrame(
        {
            "company_id": ["TCS"],
            "open_price": [-1],
            "high_price": [100],
            "low_price": [90],
        }
    )

    validator.check_dq15_stock_prices(stock)

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-15"


# =====================================================
# DQ-16
# =====================================================


def test_dq16_invalid_peer_group_mapping():

    validator = DataValidator()

    companies = pd.DataFrame({"id": ["TCS"]})

    peers = pd.DataFrame({"company_id": ["INFY"]})

    validator.check_dq16_peer_groups(
        peers,
        companies,
    )

    assert len(validator.violations) == 1
    assert validator.violations[0]["rule_id"] == "DQ-16"
