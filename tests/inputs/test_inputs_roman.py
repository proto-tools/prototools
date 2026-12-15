import pytest

from prototools.inputs.roman import roman_input
from prototools.validators.base import ValidatorsException


def test_roman_input_valid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "X")
    assert roman_input() == "X"


def test_roman_input_complex_value(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "MMXXVI")
    assert roman_input() == "MMXXVI"


def test_roman_input_invalid_then_valid(monkeypatch):
    values = iter(["ABC", "X"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert roman_input() == "X"


def test_roman_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "ABC")
    assert roman_input(default="X", limit=1) == "X"


def test_roman_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert roman_input(blank=True) == ""


def test_roman_input_strip(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  XIV  ")
    assert roman_input() == "XIV"


def test_roman_input_strip_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  XIV  ")
    with pytest.raises(ValidatorsException):
        roman_input(strip=False, limit=1)


def test_roman_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "xiv")
    assert roman_input(function=str.upper) == "XIV"


def test_roman_input_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "XIV")

    def validation(value):
        return value.lower()

    assert roman_input(validation=validation) == "xiv"


def test_roman_input_invalid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "ABC")
    with pytest.raises(ValidatorsException):
        roman_input(limit=1)
