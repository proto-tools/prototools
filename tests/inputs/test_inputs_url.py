import pytest

from prototools.inputs.url import url_input
from prototools.validators.base import ValidatorsException


def test_url_input_http(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "http://example.com")
    assert url_input() == "http://example.com"


def test_url_input_https(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "https://example.com")
    assert url_input() == "https://example.com"


def test_url_input_custom_scheme(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "ftp://example.com/file.txt")
    assert url_input(schemes=("ftp",)) == "ftp://example.com/file.txt"


def test_url_input_invalid_then_valid(monkeypatch):
    values = iter(["invalid", "https://example.com"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert url_input() == "https://example.com"


def test_url_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    assert (
        url_input(default="https://fallback.example.com", limit=1)
        == "https://fallback.example.com"
    )


def test_url_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert url_input(blank=True) == ""


def test_url_input_strip(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  https://example.com  ")
    assert url_input() == "https://example.com"


def test_url_input_strip_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  https://example.com  ")
    with pytest.raises(ValidatorsException):
        url_input(strip=False, limit=1)


def test_url_input_allow_regex(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "https://example.com/path")
    assert url_input(allow_regex=[r"example\.com"]) == "https://example.com/path"


def test_url_input_block_regex(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "https://blocked.example.com")
    with pytest.raises(ValidatorsException):
        url_input(block_regex=[r"blocked"], limit=1)


def test_url_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "https://example.com")
    assert url_input(function=lambda value: value.strip()) == "https://example.com"


def test_url_input_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "https://example.com")

    def validation(value):
        return value.upper()

    assert url_input(validation=validation) == "HTTPS://EXAMPLE.COM"
