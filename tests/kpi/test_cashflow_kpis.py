"""
Unit tests for cashflow_kpis.py
"""

from src.analytics.cashflow_kpis import (
    calculate_capex_intensity,
    calculate_capital_allocation_pattern,
    calculate_cfo_quality_score,
    calculate_fcf_conversion_rate,
    calculate_free_cash_flow,
)

# --------------------------------------------------
# Free Cash Flow
# --------------------------------------------------


def test_free_cash_flow():
    assert calculate_free_cash_flow(500, -200) == 300


def test_free_cash_flow_negative():
    assert calculate_free_cash_flow(100, -300) == -200


# --------------------------------------------------
# CFO Quality Score
# --------------------------------------------------


def test_cfo_quality_high():
    score, label = calculate_cfo_quality_score(150, 100)

    assert score == 1.5
    assert label == "High Quality"


def test_cfo_quality_moderate():
    score, label = calculate_cfo_quality_score(75, 100)

    assert score == 0.75
    assert label == "Moderate"


def test_cfo_quality_accrual_risk():
    score, label = calculate_cfo_quality_score(40, 100)

    assert score == 0.4
    assert label == "Accrual Risk"


def test_cfo_quality_pat_zero():
    score, label = calculate_cfo_quality_score(100, 0)

    assert score is None
    assert label is None


# --------------------------------------------------
# CapEx Intensity
# --------------------------------------------------


def test_capex_asset_light():
    value, label = calculate_capex_intensity(-20, 1000)

    assert value == 2
    assert label == "Asset Light"


def test_capex_moderate():
    value, label = calculate_capex_intensity(-50, 1000)

    assert value == 5
    assert label == "Moderate"


def test_capex_capital_intensive():
    value, label = calculate_capex_intensity(-120, 1000)

    assert value == 12
    assert label == "Capital Intensive"


def test_capex_sales_zero():
    value, label = calculate_capex_intensity(-50, 0)

    assert value is None
    assert label is None


# --------------------------------------------------
# FCF Conversion
# --------------------------------------------------


def test_fcf_conversion():
    assert calculate_fcf_conversion_rate(200, 400) == 50


def test_fcf_conversion_zero_operating_profit():
    assert calculate_fcf_conversion_rate(100, 0) is None


# --------------------------------------------------
# Capital Allocation Pattern
# --------------------------------------------------


def test_pattern_reinvestor():
    assert (
        calculate_capital_allocation_pattern(
            500,
            -200,
            -100,
            0.8,
        )
        == "Reinvestor"
    )


def test_pattern_shareholder_returns():
    assert (
        calculate_capital_allocation_pattern(
            500,
            -200,
            -100,
            1.5,
        )
        == "Shareholder Returns"
    )


def test_pattern_liquidating_assets():
    assert (
        calculate_capital_allocation_pattern(
            500,
            100,
            -50,
            1.0,
        )
        == "Liquidating Assets"
    )


def test_pattern_distress_signal():
    assert (
        calculate_capital_allocation_pattern(
            -200,
            100,
            100,
            0.4,
        )
        == "Distress Signal"
    )


def test_pattern_growth_funded_by_debt():
    assert (
        calculate_capital_allocation_pattern(
            -200,
            -100,
            300,
            0.6,
        )
        == "Growth Funded by Debt"
    )


def test_pattern_cash_accumulator():
    assert (
        calculate_capital_allocation_pattern(
            100,
            100,
            100,
            1.1,
        )
        == "Cash Accumulator"
    )


def test_pattern_pre_revenue():
    assert (
        calculate_capital_allocation_pattern(
            -100,
            -100,
            -100,
            0.2,
        )
        == "Pre-Revenue"
    )


def test_pattern_mixed():
    assert (
        calculate_capital_allocation_pattern(
            100,
            -100,
            200,
            0.8,
        )
        == "Mixed"
    )
