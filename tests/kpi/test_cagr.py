from src.analytics.cagr import (
    calculate_cagr,
    calculate_eps_cagr_3yr,
    calculate_pat_cagr_3yr,
    calculate_revenue_cagr_3yr,
)


def test_normal_cagr():
    cagr, flag = calculate_cagr(
        start_value=100,
        end_value=200,
        years=5,
    )
    assert cagr is not None
    assert round(cagr, 2) == 14.87
    assert flag is None


def test_turnaround():
    cagr, flag = calculate_cagr(
        start_value=-100,
        end_value=50,
        years=5,
    )

    assert cagr is None
    assert flag == "TURNAROUND"


def test_decline_to_loss():
    cagr, flag = calculate_cagr(
        start_value=100,
        end_value=-50,
        years=5,
    )

    assert cagr is None
    assert flag == "DECLINE_TO_LOSS"


def test_both_negative():
    cagr, flag = calculate_cagr(
        start_value=-100,
        end_value=-200,
        years=5,
    )

    assert cagr is None
    assert flag == "BOTH_NEGATIVE"


def test_zero_base():
    cagr, flag = calculate_cagr(
        start_value=0,
        end_value=100,
        years=5,
    )

    assert cagr is None
    assert flag == "ZERO_BASE"


def test_insufficient_years():
    cagr, flag = calculate_cagr(
        start_value=100,
        end_value=200,
        years=0,
    )

    assert cagr is None
    assert flag == "INSUFFICIENT"


def test_positive_growth():
    cagr, flag = calculate_cagr(
        start_value=200,
        end_value=400,
        years=10,
    )
    assert cagr is not None
    assert round(cagr, 2) == 7.18
    assert flag is None


def test_no_growth():
    cagr, flag = calculate_cagr(
        start_value=500,
        end_value=500,
        years=5,
    )

    assert cagr == 0
    assert flag is None


def test_small_growth():
    cagr, flag = calculate_cagr(
        start_value=100,
        end_value=110,
        years=5,
    )
    assert cagr is not None
    assert round(cagr, 2) == 1.92
    assert flag is None


def test_large_growth():
    cagr, flag = calculate_cagr(
        start_value=50,
        end_value=500,
        years=10,
    )
    assert cagr is not None
    assert round(cagr, 2) == 25.89
    assert flag is None


def test_revenue_cagr_3yr():
    cagr, flag = calculate_revenue_cagr_3yr(
        start_revenue=100,
        end_revenue=200,
    )

    assert cagr is not None
    assert round(cagr, 2) == 25.99
    assert flag is None


def test_pat_cagr_3yr():
    cagr, flag = calculate_pat_cagr_3yr(
        start_pat=100,
        end_pat=200,
    )

    assert cagr is not None
    assert round(cagr, 2) == 25.99
    assert flag is None


def test_eps_cagr_3yr():
    cagr, flag = calculate_eps_cagr_3yr(
        start_eps=10,
        end_eps=20,
    )

    assert cagr is not None
    assert round(cagr, 2) == 25.99
    assert flag is None
