"""Unit tests for normalizer.normalize() - number/unit/abbreviation conversion.

Cases are drawn directly from the README's own documented examples, so the
docs and the behavior can never silently drift apart.
"""
from __future__ import annotations

import normalizer


def test_integer_with_comma_and_unit():
    assert normalizer.normalize("15,200kg") == "fifteen thousand two hundred kilograms"


def test_plain_decimal():
    assert normalizer.normalize("3.14") == "3 point one four"


def test_decimal_with_unit():
    assert normalizer.normalize("1.62 m/s") == "1 point six two metres per second"


def test_temperature_celsius():
    assert normalizer.normalize("127°C") == "127 degrees Celsius"


def test_temperature_fahrenheit():
    assert normalizer.normalize("98°F") == "98 degrees Fahrenheit"


def test_currency_usd():
    assert normalizer.normalize("$2.6") == "2 point six dollars"


def test_currency_gbp_and_eur():
    assert "pounds" in normalizer.normalize("£10")
    assert "euros" in normalizer.normalize("€5.50")


def test_percentage():
    assert normalizer.normalize("16.5%") == "16 point five percent"


def test_ordinals():
    assert normalizer.normalize("1st") == "first"
    assert normalizer.normalize("2nd") == "second"
    assert normalizer.normalize("the 3rd item") == "the third item"


def test_ordinal_outside_lookup_table_is_left_unchanged():
    # 21 IS in the table (twenty-first); 26 is not, so it should pass through.
    assert normalizer.normalize("26th") == "26th"


def test_abbreviations():
    assert normalizer.normalize("e.g. this") == "for example this"
    assert normalizer.normalize("i.e. that") == "that is that"
    assert normalizer.normalize("Dr. Smith") == "Doctor Smith"


def test_large_standalone_integer():
    assert normalizer.normalize("34500") == "thirty-four thousand five hundred"


def test_comma_number_without_unit():
    assert normalizer.normalize("There are 15,200 items") == \
        "There are fifteen thousand two hundred items"


def test_plain_text_unaffected():
    text = "Nothing to convert here."
    assert normalizer.normalize(text) == text
