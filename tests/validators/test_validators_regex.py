import re

import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.regex import validate_regex


def test_valid_match():
    assert validate_regex("hello 123", r"\d+") == "123"


def test_returns_matched_portion():
    assert validate_regex("abc@example.com", r"@\w+\.\w+") == "@example.com"


def test_no_match():
    with pytest.raises(ValidationException):
        validate_regex("hello", r"\d+")


def test_compiled_pattern():
    pattern = re.compile(r"\d+")
    assert validate_regex("hello 123", pattern) == "123"


def test_flags():
    assert validate_regex("Hello", r"hello", flags=re.IGNORECASE) == "Hello"


def test_strip():
    assert validate_regex("  hello  ", r"hello") == "hello"


def test_strip_false():
    with pytest.raises(ValidationException):
        validate_regex("  hello  ", r"^hello$", strip=False)


def test_blank():
    assert validate_regex("", r"\d+", blank=True) == ""


def test_blank_whitespace():
    assert validate_regex("   ", r"\d+", blank=True) == ""


def test_blank_not_allowed():
    with pytest.raises(ValidationException):
        validate_regex("", r"\d+")


def test_custom_exception_message():
    with pytest.raises(ValidationException) as exc:
        validate_regex("hello", r"\d+", exc_msg="Invalid value")
    assert str(exc.value) == "Invalid value"


def test_allow_regex():
    assert (
        validate_regex(
            "user@example.com", r"@\w+\.\w+", allow_regex=[r"@example\.com$"]
        )
        == "@example.com"
    )


def test_allow_regex_rejects():
    with pytest.raises(ValidationException):
        validate_regex("user@other.com", r"@\w+\.\w+", allow_regex=[r"@example\.com$"])


def test_allow_regex_compiled_pattern():
    pattern = re.compile(r"@example\.com$")
    assert (
        validate_regex("user@example.com", r"@\w+\.\w+", allow_regex=[pattern])
        == "@example.com"
    )


def test_block_regex():
    with pytest.raises(ValidationException):
        validate_regex(
            "user@blocked.com", r"@\w+\.\w+", block_regex=[r"@blocked\.com$"]
        )


def test_block_regex_custom_message():
    with pytest.raises(ValidationException) as exc:
        validate_regex(
            "user@blocked.com",
            r"@\w+\.\w+",
            block_regex=[(r"@blocked\.com$", "Blocked value")],
        )
    assert str(exc.value) == "Blocked value"


def test_block_regex_compiled_pattern():
    pattern = re.compile(r"@blocked\.com$")
    with pytest.raises(ValidationException):
        validate_regex("user@blocked.com", r"@\w+\.\w+", block_regex=[pattern])


def test_allow_and_block_regex():
    with pytest.raises(ValidationException):
        validate_regex(
            "user@blocked.com",
            r"@\w+\.\w+",
            allow_regex=[r"@example\.com$"],
            block_regex=[r"@blocked\.com$"],
        )


def test_invalid_regex_type():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", 123)  # type: ignore[arg-type]


def test_invalid_flags_type():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", flags="i")  # type: ignore[arg-type]


def test_invalid_regex_pattern():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", "[")


def test_invalid_allow_regex_type():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", allow_regex=[123])  # type: ignore[list-item]


def test_invalid_allow_regex_string():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", allow_regex="hello")


def test_invalid_allow_regex_pattern():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", allow_regex=["["])


def test_invalid_block_regex_type():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", block_regex=[123])  # type: ignore[list-item]


def test_invalid_block_regex_string():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", block_regex="hello")


def test_invalid_block_regex_tuple_length():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", block_regex=[(r"hello",)])  # type: ignore[list-item]


def test_invalid_block_regex_tuple_regex_type():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", block_regex=[(123, "Blocked")])  # type: ignore[list-item]


def test_invalid_block_regex_tuple_message_type():
    with pytest.raises(ValidatorsException):
        validate_regex("hello", r"hello", block_regex=[(r"hello", 123)])  # type: ignore[list-item]


def test_error_value_is_truncated():
    value = "x" * 100
    with pytest.raises(ValidationException) as exc:
        validate_regex(value, r"y")
    assert len(str(exc.value)) < 100
