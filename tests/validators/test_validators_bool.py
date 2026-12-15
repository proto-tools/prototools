import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.bool import validate_bool
from prototools.validators.decorators import validate


def test_validate_bool():
    assert validate_bool("True") is True
    assert validate_bool("False") is False


def test_validate_bool_case_insensitive():
    assert validate_bool("true") is True
    assert validate_bool("FALSE") is False


def test_validate_bool_accepts_first_character():
    assert validate_bool("T") is True
    assert validate_bool("f") is False


def test_validate_bool_custom_values():
    assert (
        validate_bool("enabled", true_value="enabled", false_value="disabled") is True
    )
    assert (
        validate_bool("disabled", true_value="enabled", false_value="disabled") is False
    )


def test_validate_bool_custom_values_first_character():
    assert validate_bool("e", true_value="enabled", false_value="disabled") is True
    assert validate_bool("D", true_value="enabled", false_value="disabled") is False


def test_validate_bool_sensitive():
    assert (
        validate_bool("TRUE", true_value="TRUE", false_value="FALSE", sensitive=True)
        is True
    )


def test_validate_bool_sensitive_rejects_wrong_case():
    with pytest.raises(ValidationException):
        validate_bool("true", true_value="TRUE", false_value="FALSE", sensitive=True)


def test_validate_bool_rejects_invalid():
    with pytest.raises(ValidationException):
        validate_bool("maybe")


def test_validate_bool_blank():
    assert validate_bool("", blank=True) == ""


def test_validate_bool_rejects_blank():
    with pytest.raises(ValidationException):
        validate_bool("")


def test_validate_bool_rejects_duplicate_values():
    with pytest.raises(ValidatorsException):
        validate_bool("true", true_value="true", false_value="true")


def test_validate_bool_rejects_case_insensitive_duplicate_values():
    with pytest.raises(ValidatorsException):
        validate_bool("true", true_value="true", false_value="TRUE")


def test_validate_bool_allows_case_duplicate_values_when_sensitive():
    assert (
        validate_bool("true", true_value="true", false_value="TRUE", sensitive=True)
        is True
    )


def test_validate_bool_rejects_same_first_character():
    with pytest.raises(ValidatorsException):
        validate_bool("true", true_value="true", false_value="toggle")


def test_validate_bool_rejects_empty_true_value():
    with pytest.raises(ValidatorsException):
        validate_bool("", true_value="")


def test_validate_bool_rejects_empty_false_value():
    with pytest.raises(ValidatorsException):
        validate_bool("", false_value="")


def test_validate_bool_sensitive_type():
    with pytest.raises(ValidatorsException):
        validate_bool("true", sensitive="true")  # type: ignore[reportArgumentType]


def test_validate_bool_decorator():
    @validate(enabled=(validate_bool, {"true_value": "yes", "false_value": "no"}))
    def configure(enabled):
        return enabled

    assert configure("yes") is True
    assert configure("n") is False
