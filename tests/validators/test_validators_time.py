import datetime

import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.decorators import validate
from prototools.validators.time import TimeValidator, validate_time


def test_validate_time():
    assert validate_time("12:00") == datetime.time(12, 0)
    assert validate_time("12:00:00") == datetime.time(12, 0)
    assert validate_time("4:00") == datetime.time(4, 0)


def test_validate_time_invalid():
    with pytest.raises(ValidationException) as exc:
        validate_time("8:61:00")
    assert str(exc.value) == "8:61:00 is not a valid time"


def test_validate_time_blank():
    assert validate_time("", blank=True) == ""


def test_validate_time_strip():
    assert validate_time(" 12:30 ") == datetime.time(12, 30)


def test_validate_time_custom_format():
    assert validate_time("01:30 PM", formats=("%I:%M %p",)) == datetime.time(13, 30)


def test_validate_time_custom_message():
    with pytest.raises(ValidationException) as exc:
        validate_time("invalid", exc_msg="Invalid time")
    assert str(exc.value) == "Invalid time"


def test_validate_time_invalid_formats():
    with pytest.raises(ValidatorsException):
        validate_time("12:30", formats="%H:%M")


def test_validate_time_decorator():
    @validate(start=(validate_time, {"formats": ("%H:%M",)}))
    def schedule(start):
        return start

    assert schedule("13:30") == datetime.time(13, 30)


def test_time_validator():
    validator = TimeValidator("13:30", formats=("%H:%M",))
    assert validator.validate() == datetime.time(13, 30)
