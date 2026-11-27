
import math

from src.dashboard.components import (
    format_currency,
    format_number,
    format_percentage,
)


def test_format_currency():
    assert format_currency(12500) == "$12,500.00"


def test_format_currency_decimal():
    assert format_currency(1250.5) == "$1,250.50"


def test_format_currency_none():
    assert format_currency(None) == "N/A"


def test_format_currency_nan():
    assert format_currency(float("nan")) == "N/A"


def test_format_number():
    assert format_number(12345.678) == "12,345.68"


def test_format_number_none():
    assert format_number(None) == "N/A"


def test_format_percentage():
    assert format_percentage(25.5) == "25.50%"


def test_format_percentage_none():
    assert format_percentage(None) == "N/A"
