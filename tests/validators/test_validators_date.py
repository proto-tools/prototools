import datetime

import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.date import DateValidator, validate_date
from prototools.validators.decorators import validate


def test_validate_date():
    assert validate_date("2014/08/01") == datetime.date(2014, 8, 1)
    assert validate_date("2020/09/24") == datetime.date(2020, 9, 24)
    assert validate_date("1/1/2020") == datetime.date(2020, 1, 1)


def test_validate_date_invalid():
    with pytest.raises(ValidationException) as exc:
        validate_date("2018-1-1")
    assert str(exc.value) == "2018-1-1 is not a valid date"


def test_validate_date_invalid_day():
    with pytest.raises(ValidationException):
        validate_date("2024/02/31")


def test_validate_date_blank():
    assert validate_date("", blank=True) == ""


def test_validate_date_strip():
    assert validate_date(" 2024/01/15 ") == datetime.date(2024, 1, 15)


def test_validate_date_custom_format():
    assert validate_date("2024-01-15", formats=("%Y-%m-%d",)) == datetime.date(
        2024, 1, 15
    )


def test_validate_date_custom_message():
    with pytest.raises(ValidationException) as exc:
        validate_date("invalid", exc_msg="Invalid date")
    assert str(exc.value) == "Invalid date"


def test_validate_date_invalid_formats():
    with pytest.raises(ValidatorsException):
        validate_date("2024-01-15", formats="%Y-%m-%d")


def test_validate_date_decorator():
    @validate(birthday=(validate_date, {"formats": ("%Y-%m-%d",)}))
    def create_user(birthday):
        return birthday

    assert create_user("2024-01-15") == datetime.date(2024, 1, 15)


def test_date_validator():
    validator = DateValidator("2024-01-15", formats=("%Y-%m-%d",))
    assert validator.validate() == datetime.date(2024, 1, 15)
