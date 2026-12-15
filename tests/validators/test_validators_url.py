import pytest

from prototools.validators.base import ValidationException, ValidatorsException
from prototools.validators.url import validate_url


def test_valid_http_url():
    assert validate_url("http://example.com") == "http://example.com"


def test_valid_https_url():
    assert validate_url("https://example.com") == "https://example.com"


def test_valid_url_with_path():
    value = "https://example.com/path/to/resource"
    assert validate_url(value) == value


def test_valid_url_with_query():
    value = "https://example.com/search?q=test"
    assert validate_url(value) == value


def test_valid_url_with_fragment():
    value = "https://example.com/page#section"
    assert validate_url(value) == value


def test_valid_url_with_port():
    value = "https://example.com:8080/path"
    assert validate_url(value) == value


def test_valid_url_with_authentication():
    value = "https://user:password@example.com/path"
    assert validate_url(value) == value


def test_invalid_url_without_scheme():
    with pytest.raises(ValidationException):
        validate_url("example.com")


def test_invalid_url_without_host():
    with pytest.raises(ValidationException):
        validate_url("https:///path")


def test_invalid_url_with_unsupported_scheme():
    with pytest.raises(ValidationException):
        validate_url("ftp://example.com")


def test_custom_schemes():
    value = "ftp://example.com/file.txt"
    assert validate_url(value, schemes=("ftp",)) == value


def test_custom_schemes_are_case_insensitive():
    value = "FTP://example.com/file.txt"
    assert validate_url(value, schemes=("ftp",)) == value


def test_invalid_schemes_type():
    with pytest.raises(ValidatorsException):
        validate_url("https://example.com", schemes=["http"])  # type: ignore[arg-type]


def test_empty_schemes():
    with pytest.raises(ValidatorsException):
        validate_url("https://example.com", schemes=())


def test_invalid_scheme_entry():
    with pytest.raises(ValidatorsException):
        validate_url("https://example.com", schemes=("http", 123))  # type: ignore[arg-type]


def test_strip():
    assert validate_url("  https://example.com  ") == "https://example.com"


def test_strip_false():
    with pytest.raises(ValidationException):
        validate_url("  https://example.com  ", strip=False)


def test_blank():
    assert validate_url("", blank=True) == ""


def test_blank_whitespace():
    assert validate_url("   ", blank=True) == ""


def test_blank_not_allowed():
    with pytest.raises(ValidationException):
        validate_url("")


def test_custom_exception_message():
    with pytest.raises(ValidationException) as exc:
        validate_url("invalid", exc_msg="Invalid URL")
    assert str(exc.value) == "Invalid URL"


def test_allow_regex():
    value = "https://example.com/path"
    assert validate_url(value, allow_regex=[r"example\.com"]) == value


def test_allow_regex_rejects():
    with pytest.raises(ValidationException):
        validate_url("https://other.com", allow_regex=[r"example\.com"])


def test_block_regex():
    with pytest.raises(ValidationException):
        validate_url("https://blocked.example.com", block_regex=[r"blocked"])


def test_block_regex_custom_message():
    with pytest.raises(ValidationException) as exc:
        validate_url(
            "https://blocked.example.com",
            block_regex=[(r"blocked", "Blocked URL")],  # type:ignore[arg-type]
        )
    assert str(exc.value) == "Blocked URL"


def test_invalid_port():
    with pytest.raises(ValidationException):
        validate_url("https://example.com:abc")


def test_error_value_is_truncated():
    value = "x" * 100
    with pytest.raises(ValidationException) as exc:
        validate_url(value)
    assert len(str(exc.value)) < 100
