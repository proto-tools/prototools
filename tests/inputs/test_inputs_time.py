from datetime import time

import pytest

from prototools.inputs.time import time_input
from prototools.validators.base import ValidatorsException


def test_time_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "12:30")
    assert time_input() == time(12, 30)


def test_time_input_with_seconds(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "12:30:45")
    assert time_input() == time(12, 30, 45)


def test_time_input_custom_format(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "1230")
    assert time_input(formats=("%H%M",)) == time(12, 30)


def test_time_input_invalid_then_valid(monkeypatch):
    values = iter(["invalid", "12:30"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert time_input() == time(12, 30)


def test_time_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    assert time_input(default=time(8, 0), limit=1) == time(8, 0)


def test_time_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert time_input(blank=True) == ""


def test_time_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "1230")
    assert time_input(formats=("%H%M",), function=lambda value: value) == time(12, 30)


def test_time_input_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "12:30")

    def validation(value):
        return "custom"

    assert time_input(validation=validation) == "custom"


def test_time_input_invalid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")
    with pytest.raises(ValidatorsException):
        time_input(limit=1)
