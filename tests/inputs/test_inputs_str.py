from prototools.inputs.string import str_input
from prototools.validators.base import ValidatorsException


def test_str_input_returns_value(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "hello")
    assert str_input() == "hello"


def test_str_input_custom_prompt(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda: "hello")
    assert str_input(prompt="Name: ") == "hello"
    output = capsys.readouterr().out
    assert "Name: " in output


def test_str_input_strips_value(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  hello  ")
    assert str_input() == "hello"


def test_str_input_strip_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "  hello  ")
    assert str_input(strip=False) == "  hello  "


def test_str_input_rejects_blank(monkeypatch):
    values = iter(["", "hello"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert str_input() == "hello"


def test_str_input_allows_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert str_input(blank=True) == ""


def test_str_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert str_input(default="fallback", limit=1) == "fallback"


def test_str_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "hello")
    assert str_input(function=lambda value: value.upper()) == "HELLO"


def test_str_input_function_and_validation(monkeypatch):
    values = iter(["hello", "123"])
    monkeypatch.setattr("builtins.input", lambda: next(values))

    def function(value):
        return value.upper()

    def validation(value):
        if value != "123":
            raise ValidatorsException("Invalid value")
        return value

    assert str_input(function=function, limit=2) == "HELLO"


def test_str_input_custom_validation(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "hello")

    def validation(value):
        if value != "hello":
            raise ValidatorsException("Invalid value")
        return value.upper()

    assert str_input(validation=validation) == "HELLO"
