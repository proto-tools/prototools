import datetime

import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.datetime import DateTimeValidator, validate_datetime
from prototools.validators.decorators import validate


def test_validate_datetime():
    assert validate_datetime("2014/08/01 12:00") == datetime.datetime(2014, 8, 1, 12, 0)


def test_validate_datetime_with_seconds():
    assert validate_datetime("2014/08/01 12:00:00") == datetime.datetime(
        2014, 8, 1, 12, 0
    )


def test_validate_datetime_invalid():
    with pytest.raises(ValidationException) as exc:
        validate_datetime("2014/08/01 12:61:00")
    assert str(exc.value) == ("2014/08/01 12:61:00 is not a valid datetime")


def test_validate_datetime_blank():
    assert validate_datetime("", blank=True) == ""


def test_validate_datetime_strip():
    assert validate_datetime(" 2014/08/01 12:00 ") == datetime.datetime(
        2014, 8, 1, 12, 0
    )


def test_validate_datetime_custom_format():
    assert validate_datetime(
        "2024-01-15 13:30", formats=("%Y-%m-%d %H:%M",)
    ) == datetime.datetime(2024, 1, 15, 13, 30)


def test_validate_datetime_rejects_string_formats():
    with pytest.raises(ValidatorsException):
        validate_datetime("2024-01-15", formats="%Y-%m-%d")


def test_validate_datetime_rejects_invalid_format():
    with pytest.raises(ValidatorsException):
        validate_datetime("2024-01-15", formats=("%Y-%m-%d %Q"))


def test_validate_datetime_rejects_non_string_format():
    with pytest.raises(ValidatorsException):
        validate_datetime("2024-01-15", formats=(123,))  # type: ignore[reportArgumentType]


def test_validate_datetime_custom_message():
    with pytest.raises(ValidationException) as exc:
        validate_datetime("invalid", exc_msg="Invalid datetime")
    assert str(exc.value) == "Invalid datetime"


def test_validate_datetime_decorator():
    @validate(value=(validate_datetime, {"formats": ("%Y-%m-%d",)}))
    def parse(value):
        return value

    assert parse("2024-01-15") == datetime.datetime(2024, 1, 15)


def test_datetime_validator():
    validator = DateTimeValidator("2024-01-15", formats=("%Y-%m-%d",))
    assert validator.validate() == datetime.datetime(2024, 1, 15)
