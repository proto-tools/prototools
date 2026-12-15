import pytest

from prototools.inputs.month import month_input
from prototools.validators.base import ValidatorsException


def test_month_input_valid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "January")
    assert month_input() == "January"


def test_month_input_spanish(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "enero")
    assert month_input(lang="es") == "enero"


def test_month_input_invalid_then_valid(monkeypatch):
    values = iter(["Invalid", "January"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert month_input() == "January"


def test_month_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "Invalid")
    assert month_input(default="January", limit=1) == "January"


def test_month_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert month_input(blank=True) == ""


def test_month_input_strip(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  January  ")
    assert month_input() == "January"


def test_month_input_strip_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  January  ")
    with pytest.raises(ValidatorsException):
        month_input(strip=False, limit=1)


def test_month_input_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "January")

    def validation(value):
        return value.upper()

    assert month_input(validation=validation) == "JANUARY"


def test_month_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "january")
    assert month_input(function=str.title) == "January"


def test_month_input_invalid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "Invalid")
    with pytest.raises(ValidatorsException):
        month_input(limit=1)
