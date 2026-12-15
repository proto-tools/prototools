import pytest

from prototools.validators.base import ValidationException, Validator
from prototools.validators.decorators import validate
from prototools.validators.string import validate_str


def test_validate_str():
    assert validate_str("hello") == "hello"


def test_validate_str_strips_whitespace():
    assert validate_str("  hello  ") == "hello"


def test_validate_str_allows_blank():
    assert validate_str("", blank=True) == ""


def test_validate_str_rejects_blank():
    with pytest.raises(ValidationException):
        validate_str("")


def test_validate_str_custom_error():
    with pytest.raises(ValidationException, match="Name is required"):
        validate_str("", exc_msg="Name is required")


def test_validate_str_converts_value_to_string():
    assert validate_str(123) == "123"


def test_validator_normalize():
    validator = Validator("  hello  ")
    assert validator.normalize() == "hello"


def test_validator_preprocess_blank():
    validator = Validator("", blank=True)
    assert validator.preprocess() == (True, "")


def test_validator_rejects_blank():
    validator = Validator("")
    with pytest.raises(ValidationException):
        validator.preprocess()


def test_validator_blank_error_in_spanish():
    validator = Validator("", lang="es")
    with pytest.raises(ValidationException, match="No se permiten valores en blanco"):
        validator.preprocess()


def test_validate_str_decorator():
    @validate(name=validate_str)
    def create_user(name):
        return name

    assert create_user("  John  ") == "John"


def test_validate_str_decorator_with_options():
    @validate(name=(validate_str, {"strip": "-"}))
    def create_user(name):
        return name

    assert create_user("---John---") == "John"
