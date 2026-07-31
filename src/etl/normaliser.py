def normalise_year(value):
    """
    Convert different year formats into a clean integer year.
    Returns None for invalid values.
    """

    if value is None:
        return None

    value = str(value).strip()

    if value == "":
        return None

    value = value.removesuffix(".0")

    try:
        return int(value)
    except ValueError:
        return None


def normalise_ticker(value):
    """
    Standardise stock ticker symbols.
    """

    if value is None:
        return None

    value = str(value).strip()

    if value == "":
        return None

    return value.upper()
