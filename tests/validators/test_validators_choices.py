import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.choices import validate_choice
from prototools.validators.decorators import validate


def test_validate_choice():
    assert validate_choice("apple", ["apple", "banana"]) == "apple"


def test_validate_choice_case_insensitive():
    assert validate_choice("APPLE", ["apple", "banana"]) == "apple"


def test_validate_choice_sensitive():
    assert validate_choice("apple", ["apple", "banana"], sensitive=True) == "apple"


def test_validate_choice_rejects_invalid():
    with pytest.raises(ValidationException):
        validate_choice("orange", ["apple", "banana"])


def test_validate_choice_numbers():
    choices = ["apple", "banana", "orange"]
    assert validate_choice("1", choices, numbers=True) == "apple"
    assert validate_choice("2", choices, numbers=True) == "banana"


def test_validate_choice_numbers_out_of_range():
    with pytest.raises(ValidationException):
        validate_choice("4", ["apple", "banana", "orange"], numbers=True)


def test_validate_choice_letters():
    choices = ["apple", "banana", "orange"]
    assert validate_choice("a", choices, letters=True) == "apple"
    assert validate_choice("B", choices, letters=True) == "banana"


def test_validate_choice_numbers_and_letters_are_mutually_exclusive():
    with pytest.raises(ValidatorsException):
        validate_choice("1", ["apple", "banana"], numbers=True, letters=True)


def test_validate_choice_letters_maximum():
    with pytest.raises(ValidatorsException):
        validate_choice("a", list(range(27)), letters=True)


def test_validate_choice_rejects_duplicates():
    with pytest.raises(ValidatorsException):
        validate_choice("a", ["a", "b", "a"])


def test_validate_choice_rejects_case_insensitive_duplicates():
    with pytest.raises(ValidatorsException):
        validate_choice("a", ["a", "A"])


def test_validate_choice_allows_case_duplicates_when_sensitive():
    validate_choice("a", ["a", "A"], sensitive=True)


def test_validate_choice_decorator_with_numbers():
    @validate(
        fruit=(
            validate_choice,
            {"choices": ["apple", "banana", "orange"], "numbers": True},
        )
    )
    def select(fruit):
        return fruit

    assert select("2") == "banana"


def test_validate_choice_decorator():
    @validate(fruit=(validate_choice, {"choices": ["apple", "banana", "orange"]}))
    def select(fruit):
        return fruit

    assert select("banana") == "banana"
