import pytest

from prototools.validators.base import ValidationException
from prototools.validators.week import validate_week


def test_valid_english_weekdays():
    days = (
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    )
    for day in days:
        assert validate_week(day) == day


def test_valid_spanish_weekdays():
    days = (
        "lunes",
        "martes",
        "miércoles",
        "jueves",
        "viernes",
        "sábado",
        "domingo",
    )
    for day in days:
        assert validate_week(day, lang="es") == day


def test_invalid_english_weekday():
    with pytest.raises(ValidationException):
        validate_week("lunes")


def test_invalid_spanish_weekday():
    with pytest.raises(ValidationException):
        validate_week("Monday", lang="es")


def test_invalid_weekday():
    with pytest.raises(ValidationException):
        validate_week("NotADay")


def test_weekday_is_case_sensitive():
    with pytest.raises(ValidationException):
        validate_week("monday")


def test_spanish_weekday_is_case_sensitive():
    with pytest.raises(ValidationException):
        validate_week("Lunes", lang="es")


def test_strip():
    assert validate_week("  Monday  ") == "Monday"


def test_strip_false():
    with pytest.raises(ValidationException):
        validate_week("  Monday  ", strip=False)


def test_blank():
    assert validate_week("", blank=True) == ""


def test_blank_whitespace():
    assert validate_week("   ", blank=True) == ""


def test_blank_not_allowed():
    with pytest.raises(ValidationException):
        validate_week("")


def test_custom_exception_message():
    with pytest.raises(ValidationException) as exc:
        validate_week("NotADay", exc_msg="Invalid weekday")
    assert str(exc.value) == "Invalid weekday"


def test_invalid_language_falls_back_to_english():
    assert validate_week("Monday", lang="fr") == "Monday"


def test_invalid_language_does_not_accept_spanish():
    with pytest.raises(ValidationException):
        validate_week("lunes", lang="fr")
