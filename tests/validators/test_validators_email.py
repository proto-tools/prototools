import re

import pytest

from prototools.validators.base import (
    ValidationException,
    ValidatorsException,
)
from prototools.validators.email import validate_email


def test_valid_email():
    assert validate_email("user@example.com") == "user@example.com"


def test_valid_email_with_subdomain():
    assert validate_email("user@mail.example.com") == "user@mail.example.com"


def test_valid_email_with_plus():
    assert validate_email("user+tag@example.com") == "user+tag@example.com"


def test_valid_email_with_dots():
    assert validate_email("first.last@example.com") == "first.last@example.com"


def test_valid_email_with_allowed_special_characters():
    assert validate_email("user_name@example.com") == "user_name@example.com"


def test_invalid_email_without_at():
    with pytest.raises(ValidationException):
        validate_email("user.example.com")


def test_invalid_email_without_domain():
    with pytest.raises(ValidationException):
        validate_email("user@")


def test_invalid_email_without_local_part():
    with pytest.raises(ValidationException):
        validate_email("@example.com")


def test_invalid_email_without_tld():
    with pytest.raises(ValidationException):
        validate_email("user@example")


def test_invalid_email_with_spaces():
    with pytest.raises(ValidationException):
        validate_email("user name@example.com")


def test_invalid_email_with_multiple_at():
    with pytest.raises(ValidationException):
        validate_email("user@@example.com")


def test_invalid_email_with_empty_domain_label():
    with pytest.raises(ValidationException):
        validate_email("user@example..com")


def test_invalid_email_with_leading_dot_in_domain():
    with pytest.raises(ValidationException):
        validate_email("user@.example.com")


def test_invalid_email_with_trailing_dot_in_domain():
    with pytest.raises(ValidationException):
        validate_email("user@example.com.")


def test_strip():
    assert validate_email("  user@example.com  ") == "user@example.com"


def test_strip_false():
    with pytest.raises(ValidationException):
        validate_email("  user@example.com  ", strip=False)


def test_blank():
    assert validate_email("", blank=True) == ""


def test_blank_with_whitespace():
    assert validate_email("   ", blank=True) == ""


def test_blank_not_allowed():
    with pytest.raises(ValidationException):
        validate_email("")


def test_custom_exception_message():
    with pytest.raises(ValidationException) as exc:
        validate_email("invalid", exc_msg="Invalid email")
    assert str(exc.value) == "Invalid email"


def test_allow_regex():
    assert (
        validate_email("user@example.com", allow_regex=[r"@example\.com$"])
        == "user@example.com"
    )


def test_allow_regex_rejects():
    with pytest.raises(ValidationException):
        validate_email("user@other.com", allow_regex=[r"@example\.com$"])


def test_allow_regex_accepts_compiled_pattern():
    pattern = re.compile(r"@example\.com$")
    assert (
        validate_email("user@example.com", allow_regex=[pattern]) == "user@example.com"
    )


def test_block_regex():
    with pytest.raises(ValidationException):
        validate_email("user@blocked.com", block_regex=[r"@blocked\.com$"])


def test_block_regex_with_custom_message():
    with pytest.raises(ValidationException) as exc:
        validate_email(
            "user@blocked.com",
            block_regex=[(r"@blocked\.com$", "Blocked domain")],
        )
    assert str(exc.value) == "Blocked domain"


def test_block_regex_compiled_pattern():
    pattern = re.compile(r"@blocked\.com$")
    with pytest.raises(ValidationException):
        validate_email("user@blocked.com", block_regex=[pattern])


def test_allow_and_block_regex():
    with pytest.raises(ValidationException):
        validate_email(
            "user@blocked.example.com",
            allow_regex=[r"@example\.com$"],
            block_regex=[r"@blocked\.example\.com$"],
        )


def test_invalid_block_regex_tuple_regex_type():
    with pytest.raises(ValidatorsException):
        validate_email("user@example.com", block_regex=[(123, "Blocked")])


def test_invalid_block_regex_tuple_length():
    with pytest.raises(ValidatorsException):
        validate_email("user@example.com", block_regex=[(r"example",)])


def test_invalid_block_regex_response_type():
    with pytest.raises(ValidatorsException):
        validate_email("user@example.com", block_regex=[(r"example", 123)])


def test_invalid_allow_regex_type():
    with pytest.raises(ValidatorsException):
        validate_email("user@example.com", allow_regex="example")


def test_invalid_regex_type():
    with pytest.raises(ValidatorsException):
        validate_email("user@example.com", allow_regex=[123])


def test_invalid_block_regex_type():
    with pytest.raises(ValidatorsException):
        validate_email("user@example.com", block_regex="example")


def test_error_value_is_truncated():
    value = "x" * 100
    with pytest.raises(ValidationException) as exc:
        validate_email(value)
    assert len(str(exc.value)) < 100


def test_error_value_is_truncated_50():
    value = "x" * 100
    with pytest.raises(ValidationException) as exc:
        validate_email(value)
    message = str(exc.value)
    assert message.startswith("x" * 50 + "...")
    assert "is not a valid email address" in message
