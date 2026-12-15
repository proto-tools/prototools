import pytest

from prototools.validators.base import (
    ValidationException,
    Validator,
    ValidatorsException,
)


def test_normalize_value():
    validator = Validator("  hello  ")
    validator.validate_parameters()
    assert validator.normalize() == "hello"


def test_strip_false_preserves_whitespace():
    validator = Validator("  hello  ", strip=False)
    validator.validate_parameters()
    assert validator.normalize() == "  hello  "


def test_blank_value_fails_by_default():
    validator = Validator("")
    with pytest.raises(ValidationException):
        validator.preprocess()


def test_blank_value_is_allowed():
    validator = Validator("", blank=True)
    return_now, value = validator.preprocess()
    assert return_now is True
    assert value == ""


def test_invalid_blank_parameter():
    validator = Validator("hello", blank="yes")  # type: ignore[reportArgumentType]
    with pytest.raises(ValidatorsException):
        validator.validate_parameters()


def test_invalid_strip_parameter():
    validator = Validator("hello", strip=123)  # type: ignore[reportArgumentType]
    with pytest.raises(ValidatorsException):
        validator.validate_parameters()


def test_custom_exception_message():
    validator = Validator("", exc_msg="Custom error")
    with pytest.raises(ValidationException, match="Custom error"):
        validator.preprocess()
