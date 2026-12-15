import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.decorators import validate
from prototools.validators.number import validate_float, validate_int, validate_number


def test_validate_number_int():
    assert validate_number("42") == 42


def test_validate_number_float():
    assert validate_number("42.5") == 42.5


def test_validate_int():
    assert validate_int("42") == 42


def test_validate_int_accepts_integer_float():
    assert validate_int("42.0") == 42


def test_validate_int_rejects_decimal():
    with pytest.raises(ValidationException):
        validate_int("42.5")


def test_validate_float():
    assert validate_float("42") == 42.0


def test_validate_float_decimal():
    assert validate_float("42.5") == 42.5


def test_validate_number_invalid():
    with pytest.raises(ValidationException):
        validate_number("abc")


def test_validate_number_min():
    with pytest.raises(ValidationException):
        validate_number("5", min=10)


def test_validate_number_max():
    with pytest.raises(ValidationException):
        validate_number("15", max=10)


def test_validate_number_lt():
    with pytest.raises(ValidationException):
        validate_number("10", lt=10)


def test_validate_number_gt():
    with pytest.raises(ValidationException):
        validate_number("10", gt=10)


def test_invalid_min_max():
    with pytest.raises(ValidatorsException):
        validate_number("10", min=20, max=10)


def test_min_and_gt_are_mutually_exclusive():
    with pytest.raises(ValidatorsException):
        validate_number("10", min=10, gt=5)


def test_max_and_lt_are_mutually_exclusive():
    with pytest.raises(ValidatorsException):
        validate_number("10", max=10, lt=20)


def test_blank_number():
    assert validate_number("", blank=True) == ""


def test_number_strip():
    assert validate_number(" 42 ") == 42


def test_custom_exception_message():
    with pytest.raises(ValidationException, match="Invalid number"):
        validate_number("abc", exc_msg="Invalid number")


def test_validate_decorator_with_positional_argument():
    @validate(age=validate_int)
    def create_user(age):
        return age

    assert create_user("25") == 25


def test_validate_decorator_with_keyword_argument():
    @validate(age=validate_int)
    def create_user(age):
        return age

    assert create_user(age="25") == 25


def test_validate_decorator_with_validator_options():
    @validate(age=(validate_int, {"min": 18, "max": 120}))
    def create_user(age):
        return age

    assert create_user("25") == 25


def test_validate_decorator_rejects_invalid_value():
    @validate(age=validate_int)
    def create_user(age):
        return age

    with pytest.raises(ValidationException):
        create_user("abc")


def test_validate_preserves_function_metadata():
    @validate(age=validate_int)
    def create_user(age):
        """Create a user."""
        return age

    assert create_user.__name__ == "create_user"
    assert create_user.__doc__ == "Create a user."
