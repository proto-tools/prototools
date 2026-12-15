from datetime import date

import pytest

from prototools.inputs.date import date_input, date_input_dmy
from prototools.validators.base import ValidatorsException


def test_date_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "2026/09/08")
    assert date_input() == date(2026, 9, 8)


def test_date_input_custom_format(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "08-09-2026")
    assert date_input(formats=("%d-%m-%Y",)) == date(2026, 9, 8)


def test_date_input_invalid_then_valid(monkeypatch):
    values = iter(["invalid", "2026/09/08"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert date_input() == date(2026, 9, 8)


def test_date_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    assert date_input(default=date(2020, 1, 1), limit=1) == date(2020, 1, 1)


def test_date_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert date_input(blank=True) == ""


def test_date_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "2026/09/08")
    result = date_input(function=lambda value: value.replace("-", "/"))
    assert result == date(2026, 9, 8)


def test_date_input_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "2026/09/08")
    called = []

    def validation(value):
        called.append(value)
        return "custom"

    assert date_input(validation=validation) == "custom"
    assert called == ["2026/09/08"]


def test_date_input_dmy(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "08/09/2026")
    assert date_input_dmy() == "08/09/2026"


def test_date_input_dmy_returns_date(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "08/09/2026")
    assert date_input_dmy(to_str=False) == date(2026, 9, 8)


def test_date_input_dmy_custom_format(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "08-09-2026")
    assert date_input_dmy(formats=("%d-%m-%Y",)) == "08/09/2026"


def test_date_input_dmy_invalid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    with pytest.raises(ValidatorsException):
        date_input_dmy(limit=1)
