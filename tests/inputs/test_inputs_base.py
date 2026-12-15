import pytest

from prototools.inputs.base import Input
from prototools.validators.base import (
    RetryLimitException,
    TimeoutException,
    ValidationException,
    ValidatorsException,
)


def test_default_prompt():
    input_handler = Input(validation=lambda value: value)
    assert input_handler.prompt == "> "


def test_custom_prompt():
    input_handler = Input(prompt="Enter value: ", validation=lambda value: value)
    assert input_handler.prompt == "Enter value: "


def test_default_value():
    input_handler = Input(default="fallback", validation=lambda value: value)
    assert input_handler.default == "fallback"


def test_timeout_():
    input_handler = Input(timeout=10, validation=lambda value: value)
    assert input_handler.timeout == 10


def test_limit():
    input_handler = Input(limit=3, validation=lambda value: value)
    assert input_handler.limit == 3


def test_function():
    function = lambda value: value.upper()
    input_handler = Input(function=function, validation=lambda value: value)
    assert input_handler.function is function


def test_validation():
    validation = lambda value: value
    input_handler = Input(validation=validation)
    assert input_handler.validation is validation


def test_invalid_prompt():
    with pytest.raises(ValidatorsException):
        Input(prompt=123, validation=lambda value: value)  # type: ignore[arg-type]


def test_invalid_timeout_type():
    with pytest.raises(ValidatorsException):
        Input(timeout="10", validation=lambda value: value)  # type: ignore[arg-type]


def test_negative_timeout():
    with pytest.raises(ValidatorsException):
        Input(timeout=-1, validation=lambda value: value)


def test_invalid_limit_type():
    with pytest.raises(ValidatorsException):
        Input(limit=1.5, validation=lambda value: value)  # type: ignore[arg-type]


def test_invalid_limit():
    with pytest.raises(ValidatorsException):
        Input(limit=0, validation=lambda value: value)


def test_invalid_function():
    with pytest.raises(ValidatorsException):
        Input(function="function", validation=lambda value: value)  # type: ignore[arg-type]


def test_missing_validation():
    with pytest.raises(ValidatorsException):
        Input()


def test_invalid_validation():
    with pytest.raises(ValidatorsException):
        Input(validation="validation")  # type: ignore[arg-type]


def test_get_returns_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "hello")
    input_handler = Input(validation=lambda value: value)
    assert input_handler.get() == "hello"


def test_get_calls_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "hello")
    input_handler = Input(
        function=lambda value: value.upper(), validation=lambda value: value
    )
    assert input_handler.get() == "HELLO"


def test_get_returns_validation_result(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "123")
    input_handler = Input(validation=lambda value: int(value))
    assert input_handler.get() == 123


def test_get_returns_input_when_validation_returns_none(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "hello")

    def validation(value):
        return None

    input_handler = Input(validation=validation)
    assert input_handler.get() == "hello"


def test_validation_failure_retries(monkeypatch):
    values = iter(["invalid", "valid"])
    monkeypatch.setattr("builtins.input", lambda: next(values))

    def validation(value):
        if value == "invalid":
            raise ValidationException("Invalid value")
        return value

    input_handler = Input(validation=validation)
    assert input_handler.get() == "valid"


def test_validation_failure_is_printed(monkeypatch, capsys):
    values = iter(["invalid", "valid"])
    monkeypatch.setattr("builtins.input", lambda: next(values))

    def validation(value):
        if value == "invalid":
            raise ValidationException("Invalid value")
        return value

    input_handler = Input(validation=validation)
    assert input_handler.get() == "valid"
    output = capsys.readouterr().out
    assert "Invalid value" in output


def test_retry_limit(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")

    def validation(value):
        raise ValidationException("Invalid value")

    input_handler = Input(limit=2, validation=validation)
    with pytest.raises(RetryLimitException):
        input_handler.get()


def test_retry_limit_returns_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")

    def validation(value):
        raise ValidationException("Invalid value")

    input_handler = Input(default="fallback", limit=2, validation=validation)
    assert input_handler.get() == "fallback"


def test_timeout(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")

    def validation(value):
        raise ValidationException("Invalid value")

    times = iter([0, 2])
    monkeypatch.setattr("prototools.inputs.base.time.monotonic", lambda: next(times))
    input_handler = Input(timeout=1, validation=validation)
    with pytest.raises(TimeoutException):
        input_handler.get()


def test_timeout_returns_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "invalid")

    def validation(value):
        raise ValidationException("Invalid value")

    times = iter([100, 102])
    monkeypatch.setattr("prototools.inputs.base.time.monotonic", lambda: next(times))
    input_handler = Input(default="fallback", timeout=1, validation=validation)
    assert input_handler.get() == "fallback"


def test_function_validation_error_retries(monkeypatch):
    values = iter(["invalid", "valid"])
    monkeypatch.setattr("builtins.input", lambda: next(values))

    def function(value):
        if value == "invalid":
            raise ValidationException("Invalid value")
        return value

    input_handler = Input(function=function, validation=lambda value: value)
    assert input_handler.get() == "valid"


def test_non_validation_exception_is_not_caught(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "hello")

    def validation(value):
        raise ValueError("Unexpected error")

    input_handler = Input(validation=validation)
    with pytest.raises(ValueError, match="Unexpected error"):
        input_handler.get()


def test_check_limits_timeout(monkeypatch):
    monkeypatch.setattr("prototools.inputs.base.time.monotonic", lambda: 101)
    input_handler = Input(timeout=1, validation=lambda value: value)
    with pytest.raises(TimeoutException):
        input_handler._check_limits(start=100, tries=1)
