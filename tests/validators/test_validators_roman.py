import pytest

from prototools.validators.base import ValidationException
from prototools.validators.roman import validate_roman


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("I", "I"),
        ("II", "II"),
        ("III", "III"),
        ("IV", "IV"),
        ("V", "V"),
        ("IX", "IX"),
        ("X", "X"),
        ("XL", "XL"),
        ("L", "L"),
        ("XC", "XC"),
        ("C", "C"),
        ("CD", "CD"),
        ("D", "D"),
        ("CM", "CM"),
        ("M", "M"),
        ("XIV", "XIV"),
        ("XLII", "XLII"),
        ("XCIX", "XCIX"),
        ("CDXLIV", "CDXLIV"),
        ("CMXCIX", "CMXCIX"),
        ("MCMLXXXIV", "MCMLXXXIV"),
        ("MMMCMXCIX", "MMMCMXCIX"),
    ],
)
def test_valid_roman(value, expected):
    assert validate_roman(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        "IIII",
        "XXXX",
        "XXXXV",
        "VV",
        "IL",
        "IC",
        "ID",
        "IM",
        "VX",
        "LC",
        "LD",
        "LM",
        "XD",
        "XM",
        "DM",
        "IIV",
        "IIX",
        "XXL",
        "XXC",
        "CCD",
        "CCM",
        "MMMM",
        "ABC",
        "123",
        "hello",
    ],
)
def test_invalid_roman(value):
    with pytest.raises(ValidationException):
        validate_roman(value)


def test_lowercase_is_invalid():
    with pytest.raises(ValidationException):
        validate_roman("xiv")


def test_strip():
    assert validate_roman("  XIV  ") == "XIV"


def test_strip_false():
    with pytest.raises(ValidationException):
        validate_roman(" XIV ", strip=False)


def test_blank():
    assert validate_roman("", blank=True) == ""


def test_blank_whitespace():
    assert validate_roman("   ", blank=True) == ""


def test_blank_not_allowed():
    with pytest.raises(ValidationException):
        validate_roman("")


def test_custom_exception_message():
    with pytest.raises(ValidationException) as exc:
        validate_roman("INVALID", exc_msg="Invalid Roman numeral")
    assert str(exc.value) == "Invalid Roman numeral"


def test_error_value_is_truncated():
    value = "X" * 100
    with pytest.raises(ValidationException) as exc:
        validate_roman(value)
    assert len(str(exc.value)) < 100
