import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.decorators import validate
from prototools.validators.yes_no import validate_yes_no


def test_validate_yes_no():
    assert validate_yes_no("yes") == "yes"
    assert validate_yes_no("no") == "no"


def test_validate_yes_no_case_insensitive():
    assert validate_yes_no("YES") == "yes"
    assert validate_yes_no("No") == "no"


def test_validate_yes_no_accepts_first_character():
    assert validate_yes_no("y") == "yes"
    assert validate_yes_no("N") == "no"


def test_validate_yes_no_custom_values():
    assert validate_yes_no("accept", yes_value="accept", no_value="reject") == "accept"


def test_validate_yes_no_custom_values_first_character():
    assert validate_yes_no("a", yes_value="accept", no_value="reject") == "accept"


def test_validate_yes_no_sensitive():
    assert (
        validate_yes_no("YES", yes_value="YES", no_value="NO", sensitive=True) == "YES"
    )


def test_validate_yes_no_sensitive_rejects_wrong_case():
    with pytest.raises(ValidationException):
        validate_yes_no("yes", yes_value="YES", no_value="NO", sensitive=True)


def test_validate_yes_no_rejects_invalid():
    with pytest.raises(ValidationException):
        validate_yes_no("maybe")


def test_validate_yes_no_blank():
    assert validate_yes_no("", blank=True) == ""


def test_validate_yes_no_rejects_blank():
    with pytest.raises(ValidationException):
        validate_yes_no("")


def test_validate_yes_no_rejects_duplicate_values():
    with pytest.raises(ValidatorsException):
        validate_yes_no("yes", yes_value="yes", no_value="yes")


def test_validate_yes_no_rejects_case_insensitive_duplicate_values():
    with pytest.raises(ValidatorsException):
        validate_yes_no("yes", yes_value="yes", no_value="YES")


def test_validate_yes_no_allows_case_duplicate_values_when_sensitive():
    assert (
        validate_yes_no("yes", yes_value="yes", no_value="YES", sensitive=True) == "yes"
    )


def test_validate_yes_no_rejects_same_first_character():
    with pytest.raises(ValidatorsException):
        validate_yes_no("yes", yes_value="yes", no_value="yep")


def test_validate_yes_no_rejects_empty_yes_value():
    with pytest.raises(ValidatorsException):
        validate_yes_no("", yes_value="")


def test_validate_yes_no_rejects_empty_no_value():
    with pytest.raises(ValidatorsException):
        validate_yes_no("", no_value="")


def test_validate_yes_no_sensitive_type():
    with pytest.raises(ValidatorsException):
        validate_yes_no("yes", sensitive="yes")  # type: ignore[reportArgmuentType]


def test_validate_yes_no_decorator():
    @validate(answer=(validate_yes_no, {"yes_value": "yes", "no_value": "no"}))
    def answer(answer):
        return answer

    assert answer("YES") == "yes"
    assert answer("n") == "no"
