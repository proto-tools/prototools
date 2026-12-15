import pytest

from prototools.inputs.email import email_input
from prototools.validators.base import ValidatorsException


def test_email_input_valid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "john@example.com")
    assert email_input() == "john@example.com"


def test_email_input_invalid_then_valid(monkeypatch):
    values = iter(["invalid", "john@example.com"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert email_input() == "john@example.com"


def test_email_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    assert (
        email_input(default="fallback@example.com", limit=1) == "fallback@example.com"
    )


def test_email_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert email_input(blank=True) == ""


def test_email_input_strip(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  john@example.com  ")
    assert email_input() == "john@example.com"


def test_email_input_strip_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  john@example.com  ")
    with pytest.raises(ValidatorsException):
        email_input(strip=False, limit=1)


def test_email_input_allow_regex(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "john@example.com")
    assert email_input(allow_regex=[r"example\.com"]) == "john@example.com"


def test_email_input_allow_regex_rejects(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "john@other.com")
    with pytest.raises(ValidatorsException):
        email_input(allow_regex=[r"example\.com"], limit=1)


def test_email_input_block_regex(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "blocked@example.com")
    with pytest.raises(ValidatorsException):
        email_input(block_regex=[r"blocked"], limit=1)


def test_email_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "john@example.com")
    assert email_input(function=str.lower) == "john@example.com"


def test_email_input_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "john@example.com")

    def validation(value):
        return value.upper()

    assert email_input(validation=validation) == "JOHN@EXAMPLE.COM"


def test_email_input_invalid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    with pytest.raises(ValidatorsException):
        email_input(limit=1)
