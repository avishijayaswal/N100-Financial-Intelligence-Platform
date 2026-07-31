from src.etl.normaliser import normalise_ticker, normalise_year

# ----------------------
# normalise_year tests
# ----------------------


def test_year_1():
    assert normalise_year("2024") == 2024


def test_year_2():
    assert normalise_year("2024.0") == 2024


def test_year_3():
    assert normalise_year(" 2024 ") == 2024


def test_year_4():
    assert normalise_year(2024) == 2024


def test_year_5():
    assert normalise_year(2024.0) == 2024


def test_year_6():
    assert normalise_year("1999") == 1999


def test_year_7():
    assert normalise_year("2000") == 2000


def test_year_8():
    assert normalise_year("2015") == 2015


def test_year_9():
    assert normalise_year("2023") == 2023


def test_year_10():
    assert normalise_year("1980") == 1980


def test_year_11():
    assert normalise_year(None) is None


def test_year_12():
    assert normalise_year("") is None


def test_year_13():
    assert normalise_year("   ") is None


def test_year_14():
    assert normalise_year("abc") is None


def test_year_15():
    assert normalise_year("20xx") is None


def test_year_16():
    assert normalise_year("2024.5") is None


def test_year_17():
    assert normalise_year("0001") == 1


def test_year_18():
    assert normalise_year("1900") == 1900


def test_year_19():
    assert normalise_year("2100") == 2100


def test_year_20():
    assert normalise_year("2022.0") == 2022


# ----------------------
# normalise_ticker tests
# ----------------------


def test_ticker_1():
    assert normalise_ticker("tcs") == "TCS"


def test_ticker_2():
    assert normalise_ticker("TCS") == "TCS"


def test_ticker_3():
    assert normalise_ticker(" TCS ") == "TCS"


def test_ticker_4():
    assert normalise_ticker("infy") == "INFY"


def test_ticker_5():
    assert normalise_ticker("InFy") == "INFY"


def test_ticker_6():
    assert normalise_ticker("reliance") == "RELIANCE"


def test_ticker_7():
    assert normalise_ticker("HDFC") == "HDFC"


def test_ticker_8():
    assert normalise_ticker(" hdfc ") == "HDFC"


def test_ticker_9():
    assert normalise_ticker("abc123") == "ABC123"


def test_ticker_10():
    assert normalise_ticker(" AbC123 ") == "ABC123"


def test_ticker_11():
    assert normalise_ticker(None) is None


def test_ticker_12():
    assert normalise_ticker("") is None


def test_ticker_13():
    assert normalise_ticker("   ") is None


def test_ticker_14():
    assert normalise_ticker("zomato") == "ZOMATO"


def test_ticker_15():
    assert normalise_ticker("paytm") == "PAYTM"
