import pytest

from prototools.inputs.week import week_input
from prototools.validators.base import ValidatorsException


def test_week_input_valid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "Monday")
    assert week_input() == "Monday"


def test_week_input_spanish(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "lunes")
    assert week_input(lang="es") == "lunes"


def test_week_input_invalid_then_valid(monkeypatch):
    values = iter(["Invalid", "Monday"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert week_input() == "Monday"


def test_week_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "Invalid")
    assert week_input(default="Monday", limit=1) == "Monday"


def test_week_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert week_input(blank=True) == ""


def test_week_input_strip(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  Monday  ")
    assert week_input() == "Monday"


def test_week_input_strip_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  Monday  ")
    with pytest.raises(ValidatorsException):
        week_input(strip=False, limit=1)


def test_week_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "monday")
    assert week_input(function=str.title) == "Monday"


def test_week_input_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "Monday")

    def validation(value):
        return value.upper()

    assert week_input(validation=validation) == "MONDAY"


def test_week_input_invalid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "Invalid")
    with pytest.raises(ValidatorsException):
        week_input(limit=1)
