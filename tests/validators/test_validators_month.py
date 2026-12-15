import pytest

from prototools.validators.base import ValidationException
from prototools.validators.month import validate_month


def test_valid_english_months():
    months = (
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    )
    for month in months:
        assert validate_month(month) == month


def test_valid_spanish_months():
    months = (
        "enero",
        "febrero",
        "marzo",
        "abril",
        "mayo",
        "junio",
        "julio",
        "agosto",
        "septiembre",
        "octubre",
        "noviembre",
        "diciembre",
    )
    for month in months:
        assert validate_month(month, lang="es") == month


def test_invalid_english_month():
    with pytest.raises(ValidationException):
        validate_month("enero")


def test_invalid_spanish_month():
    with pytest.raises(ValidationException):
        validate_month("January", lang="es")


def test_invalid_month():
    with pytest.raises(ValidationException):
        validate_month("NotAMonth")


def test_month_is_case_sensitive():
    with pytest.raises(ValidationException):
        validate_month("january")


def test_spanish_month_is_case_sensitive():
    with pytest.raises(ValidationException):
        validate_month("Enero", lang="es")


def test_strip():
    assert validate_month("  January  ") == "January"


def test_strip_false():
    with pytest.raises(ValidationException):
        validate_month("  January  ", strip=False)


def test_blank():
    assert validate_month("", blank=True) == ""


def test_blank_whitespace():
    assert validate_month("   ", blank=True) == ""


def test_blank_not_allowed():
    with pytest.raises(ValidationException):
        validate_month("")


def test_custom_exception_message():
    with pytest.raises(ValidationException) as exc:
        validate_month("NotAMonth", exc_msg="Invalid month")
    assert str(exc.value) == "Invalid month"


def test_invalid_language_falls_back_to_english():
    assert validate_month("January", lang="fr") == "January"


def test_invalid_language_does_not_accept_spanish():
    with pytest.raises(ValidationException):
        validate_month("enero", lang="fr")
