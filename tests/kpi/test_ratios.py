import logging

from src.analytics.ratios import (
    calculate_asset_turnover,
    calculate_debt_free_label,
    calculate_debt_to_equity,
    calculate_debt_to_equity_trend,
    calculate_high_leverage_flag,
    calculate_interest_coverage_ratio,
    calculate_interest_coverage_warning,
    calculate_net_debt,
    calculate_net_profit_margin,
    calculate_operating_profit_margin,
    calculate_return_on_assets,
    calculate_return_on_capital_employed,
    calculate_return_on_equity,
)


def test_calculate_net_profit_margin():
    result = calculate_net_profit_margin(
        net_profit=200,
        sales=1000,
    )

    assert result == 20.0


def test_net_profit_margin_zero_sales():
    result = calculate_net_profit_margin(
        net_profit=100,
        sales=0,
    )

    assert result is None


def test_calculate_operating_profit_margin():
    result = calculate_operating_profit_margin(
        operating_profit=300,
        sales=1000,
        reported_opm=30.0,
    )

    assert result == 30.0


def test_operating_profit_margin_logs_warning(caplog):
    with caplog.at_level(logging.WARNING):
        calculate_operating_profit_margin(
            operating_profit=300,
            sales=1000,
            reported_opm=25.0,
            company_id="ABB",
            year="Mar 2024",
        )

    assert "OPM mismatch" in caplog.text


def test_calculate_return_on_equity():
    result = calculate_return_on_equity(
        net_profit=120,
        equity_capital=100,
        reserves=500,
    )

    assert result == 20.0


def test_return_on_equity_negative_equity():
    result = calculate_return_on_equity(
        net_profit=100,
        equity_capital=100,
        reserves=-150,
    )

    assert result is None


def test_calculate_return_on_capital_employed():
    result = calculate_return_on_capital_employed(
        operating_profit=500,
        other_income=50,
        equity_capital=800,
        reserves=1200,
        borrowings=1000,
    )

    assert result == 18.333333333333332


def test_return_on_assets_zero_assets():
    result = calculate_return_on_assets(
        net_profit=250,
        total_assets=0,
    )

    assert result is None


def test_debt_to_equity_normal():
    result = calculate_debt_to_equity(
        borrowings=400,
        equity_capital=100,
        reserves=300,
    )

    assert result == 1.0


def test_debt_to_equity_debt_free():
    result = calculate_debt_to_equity(
        borrowings=0,
        equity_capital=100,
        reserves=200,
    )

    assert result == 0


def test_debt_to_equity_negative_equity():
    result = calculate_debt_to_equity(
        borrowings=100,
        equity_capital=50,
        reserves=-100,
    )

    assert result is None


def test_high_leverage_flag_true():
    result = calculate_high_leverage_flag(
        debt_to_equity=6.2,
        broad_sector="Industrials",
    )

    assert result is True


def test_high_leverage_flag_financials():
    result = calculate_high_leverage_flag(
        debt_to_equity=10,
        broad_sector="Financials",
    )

    assert result is False


def test_interest_coverage_ratio_normal():
    result = calculate_interest_coverage_ratio(
        operating_profit=120,
        other_income=30,
        interest=10,
    )

    assert result == 15


def test_interest_coverage_ratio_zero_interest():
    result = calculate_interest_coverage_ratio(
        operating_profit=100,
        other_income=20,
        interest=0,
    )

    assert result is None


def test_debt_free_label():
    result = calculate_debt_free_label(None)

    assert result == "Debt Free"


def test_interest_coverage_warning_true():
    result = calculate_interest_coverage_warning(1.2)

    assert result is True


def test_interest_coverage_warning_false():
    result = calculate_interest_coverage_warning(3.5)

    assert result is False


def test_net_debt():
    result = calculate_net_debt(
        borrowings=500,
        investments=150,
    )

    assert result == 350


def test_asset_turnover():
    result = calculate_asset_turnover(
        sales=1000,
        total_assets=500,
    )

    assert result == 2


def test_asset_turnover_zero_assets():
    result = calculate_asset_turnover(
        sales=1000,
        total_assets=0,
    )

    assert result is None


def test_debt_to_equity_trend_improving():
    result = calculate_debt_to_equity_trend(
        previous_debt_to_equity=2.0,
        current_debt_to_equity=1.2,
    )

    assert result == "Improving"


def test_debt_to_equity_trend_worsening():
    result = calculate_debt_to_equity_trend(
        previous_debt_to_equity=1.0,
        current_debt_to_equity=2.5,
    )

    assert result == "Worsening"


def test_debt_to_equity_trend_stable():
    result = calculate_debt_to_equity_trend(
        previous_debt_to_equity=1.5,
        current_debt_to_equity=1.5,
    )

    assert result == "Stable"
