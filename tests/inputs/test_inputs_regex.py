import re

import pytest

from prototools.inputs.regex import regex_input
from prototools.validators.base import ValidationException, ValidatorsException


def test_regex_input_returns_value(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "123")
    assert regex_input(r"\d+") == "123"


def test_regex_input_returns_matched_value(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "abc123def")
    assert regex_input(r"\d+") == "123"


def test_regex_input_retries(monkeypatch):
    values = iter(["abc", "123"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert regex_input(r"\d+") == "123"


def test_regex_input_calls_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "abc")
    assert (
        regex_input(r"ABC", flags=re.IGNORECASE, function=lambda value: value.upper())
        == "ABC"
    )


def test_regex_input_allow_regex(monkeypatch):
    values = iter(["other", "admin"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert regex_input(r".+", allow_regex=[r"admin"]) == "admin"


def test_regex_input_block_regex(monkeypatch):
    values = iter(["blocked", "valid"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert regex_input(r".+", block_regex=[r"blocked"]) == "valid"


def test_regex_input_block_regex_custom_message(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "blocked")
    with pytest.raises(ValidationException, match="Blocked"):
        regex_input(r".+", block_regex=[(r"blocked", "Blocked")], limit=1)


def test_regex_input_compiled_pattern(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "123")
    pattern = re.compile(r"\d+")
    assert regex_input(pattern) == "123"


def test_regex_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert regex_input(r".+", blank=True) == ""


def test_regex_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    assert regex_input(r"\d+", default="fallback", limit=1) == "fallback"


def test_regex_input_invalid_regex(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "test")
    with pytest.raises(ValidatorsException):
        regex_input("[")


def test_regex_input_invalid_flags(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "test")
    with pytest.raises(ValidatorsException):
        regex_input(r"\d+", flags="invalid")  # type: ignore[arg-type]
