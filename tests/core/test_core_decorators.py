import warnings

import pytest

from prototools.core.decorators import (
    PLUGINS,
    RetryableError,
    banner,
    counter,
    debug,
    handle_error,
    inject,
    obsolete,
    register,
    repeat,
    retry,
    singleton,
    slow_down,
    timer,
)


def test_counter_counts_calls(capsys: pytest.CaptureFixture[str]) -> None:
    @counter
    def update() -> str:
        return "updated"

    assert update.calls == 0
    assert update() == "updated"
    assert update() == "updated"
    assert update.calls == 2
    output = capsys.readouterr().out
    assert "Call 1 of 'update'" in output
    assert "Call 2 of 'update'" in output


def test_counter_preserves_function_metadata() -> None:
    def original_function() -> str:
        """Original function documentation."""
        return "value"

    decorated = counter(original_function)
    assert getattr(decorated, "__name__", None) == "original_function"
    assert getattr(decorated, "__doc__", None) == "Original function documentation."


def test_counter_passes_arguments() -> None:
    @counter
    def add(left: int, right: int) -> int:
        return left + right

    assert add(2, 3) == 5


def test_counter_preserves_exception() -> None:
    @counter
    def fail() -> None:
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        fail()
    assert fail.calls == 1


def test_debug_returns_function_value(capsys: pytest.CaptureFixture[str]) -> None:
    @debug
    def greet(name: str) -> str:
        return f"Hello {name}"

    assert greet("ProtoTools") == "Hello ProtoTools"
    output = capsys.readouterr().out
    assert "Calling: greet('ProtoTools')" in output
    assert "'greet' returned 'Hello ProtoTools'" in output


def test_debug_formats_keyword_arguments(capsys: pytest.CaptureFixture[str]) -> None:
    @debug
    def configure(name: str, enabled: bool = True) -> str:
        return name

    configure(name="test", enabled=False)
    output = capsys.readouterr().out
    assert "name='test'" in output
    assert "enabled=False" in output


def test_debug_preserves_function_metadata() -> None:
    @debug
    def function() -> str:
        """A documented function."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "A documented function."


def test_debug_propagates_exception() -> None:
    @debug
    def fail() -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        fail()


def test_obsolete_emits_deprecation_warning() -> None:
    @obsolete("use new_function() instead")
    def old_function() -> str:
        return "old"

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = old_function()
    assert result == "old"
    assert len(caught) == 1
    assert caught[0].category is DeprecationWarning
    assert "old_function" in str(caught[0].message)
    assert "use new_function() instead" in str(caught[0].message)


def test_obsolete_warns_on_every_call() -> None:
    @obsolete("deprecated")
    def function() -> None:
        pass

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        function()
        function()
    assert len(caught) == 2


def test_obsolete_preserves_function_metadata() -> None:
    @obsolete("deprecated")
    def function() -> str:
        """Original documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Original documentation."


def test_register_registers_function() -> None:
    PLUGINS.clear()

    @register
    def test_plugin() -> str:
        return "plugin"

    assert PLUGINS["test_plugin"] is test_plugin
    assert test_plugin() == "plugin"


def test_register_returns_original_function() -> None:
    def plugin() -> str:
        return "value"

    result = register(plugin)
    assert result is plugin


def test_register_replaces_plugin_with_same_name() -> None:
    PLUGINS.clear()

    def first_plugin() -> str:
        return "first"

    register(first_plugin)

    def second_plugin() -> str:
        return "second"

    second_plugin.__name__ = "first"
    register(second_plugin)
    assert PLUGINS["first"] is second_plugin


def test_slow_down_delays_execution(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[float] = []

    def fake_sleep(seconds: float) -> None:
        calls.append(seconds)

    monkeypatch.setattr("prototools.core.decorators.time.sleep", fake_sleep)

    @slow_down(seconds=2.5)
    def function() -> str:
        return "done"

    assert function() == "done"
    assert calls == [2.5]


def test_slow_down_supports_bare_decorator(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[float] = []
    monkeypatch.setattr(
        "prototools.core.decorators.time.sleep", lambda seconds: calls.append(seconds)
    )

    @slow_down
    def function() -> str:
        return "done"

    assert function() == "done"
    assert calls == [1.0]


def test_slow_down_rejects_negative_seconds() -> None:
    with pytest.raises(ValueError, match="seconds"):
        slow_down(seconds=-1)


def test_slow_down_preserves_metadata() -> None:
    @slow_down(seconds=0)
    def function() -> str:
        """Documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Documentation."


def test_timer_returns_function_value(capsys: pytest.CaptureFixture[str]) -> None:
    @timer
    def calculate() -> int:
        return 42

    assert calculate() == 42
    output = capsys.readouterr().out
    assert "Finished 'calculate' in " in output
    assert "secs" in output


def test_timer_uses_custom_colors() -> None:
    @timer(fg="green", bg="black")
    def function() -> str:
        return "value"

    assert function() == "value"


def test_timer_supports_bare_decorator() -> None:
    @timer
    def function() -> str:
        return "value"

    assert function() == "value"


def test_timer_preserves_metadata() -> None:
    @timer
    def function() -> str:
        """Timer documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Timer documentation."


def test_timer_reports_elapsed_time(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    timestamps = iter([10.0, 10.125])
    monkeypatch.setattr(
        "prototools.core.decorators.time.perf_counter",
        lambda: next(timestamps),
    )

    @timer
    def function() -> str:
        return "value"

    assert function() == "value"
    output = capsys.readouterr().out
    assert "0.125000 secs" in output


def test_repeat_repeats_function() -> None:
    calls: list[int] = []

    @repeat(n=4)
    def function(value: int) -> int:
        calls.append(value)
        return value

    assert function(10) == 10
    assert calls == [10, 10, 10, 10]


def test_repeat_returns_last_result() -> None:
    counter = 0

    @repeat(n=3)
    def function() -> int:
        nonlocal counter
        counter += 1
        return counter

    assert function() == 3


def test_repeat_supports_bare_decorator() -> None:
    calls = 0

    @repeat
    def function() -> None:
        nonlocal calls
        calls += 1

    function()
    assert calls == 2


def test_repeat_rejects_zero_repetitions() -> None:
    with pytest.raises(ValueError, match="n"):
        repeat(n=0)


def test_repeat_rejects_negative_repetitions() -> None:
    with pytest.raises(ValueError, match="n"):
        repeat(n=-1)


def test_repeat_preserves_metadata() -> None:
    @repeat(n=2)
    def function() -> str:
        """Repeat documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Repeat documentation."


def test_singleton_returns_same_instance() -> None:
    class Service:
        def __init__(self) -> None:
            self.value = 1

    SingletonService = singleton(Service)
    first = SingletonService()
    second = SingletonService()
    assert first is second
    assert first.value == 1


def test_singleton_only_initializes_once() -> None:
    class Service:
        initialization_count = 0

        def __init__(self) -> None:
            Service.initialization_count += 1

    SingletonService = singleton(Service)
    SingletonService()
    SingletonService()
    SingletonService()
    assert Service.initialization_count == 1


def test_singleton_preserves_class_metadata() -> None:
    @singleton
    class Settings:
        """Application settings."""

    assert Settings.__name__ == "Settings"
    assert Settings.__doc__ == "Application settings."


def test_singleton_preserves_inheritance() -> None:
    class Base:
        def method(self) -> str:
            return "base"

    @singleton
    class Child(Base):
        pass

    instance = Child()
    assert isinstance(instance, Child)
    assert isinstance(instance, Base)
    assert instance.method() == "base"


def test_banner_prints_expected_output(
    capsys: pytest.CaptureFixture[str],
) -> None:
    @banner("ProtoTools", width=20)
    def function() -> None:
        print("Hello")

    function()
    output = capsys.readouterr().out.splitlines()
    assert len(output) == 4
    assert output[0] == output[3]
    assert output[1] == "ProtoTools".center(20)
    assert output[2] == "Hello"


def test_banner_runs_function_after_title(
    capsys: pytest.CaptureFixture[str],
) -> None:
    @banner("Test", width=10)
    def function() -> None:
        print("FUNCTION")

    function()
    output = capsys.readouterr().out.splitlines()
    assert output[0] == output[3]
    assert output[1] == "Test".center(10)
    assert output[2] == "FUNCTION"


def test_banner_returns_function_value() -> None:
    @banner("Test", width=20)
    def function() -> int:
        return 42

    assert function() == 42


def test_banner_rejects_zero_width() -> None:
    with pytest.raises(ValueError, match="width"):
        banner("Test", width=0)


def test_banner_rejects_negative_width() -> None:
    with pytest.raises(ValueError, match="width"):
        banner("Test", width=-1)


def test_banner_supports_custom_border_style() -> None:
    @banner("Test", width=10, style="light")
    def function() -> str:
        return "value"

    assert function() == "value"


def test_banner_preserves_metadata() -> None:
    @banner("Test")
    def function() -> str:
        """Banner documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Banner documentation."


def test_inject_injects_after_function() -> None:
    events: list[str] = []

    def injected(value: str) -> None:
        events.append(value)

    @inject(injected, values=("after",))
    def function() -> None:
        events.append("function")

    function()
    assert events == ["function", "after"]


def test_inject_injects_before_function() -> None:
    events: list[str] = []

    def injected(value: str) -> None:
        events.append(value)

    @inject(injected, values=("before",), after=False)
    def function() -> None:
        events.append("function")

    function()
    assert events == ["before", "function"]


def test_inject_injects_without_values() -> None:
    calls = 0

    def injected() -> None:
        nonlocal calls
        calls += 1

    @inject(injected)
    def function() -> None:
        pass

    function()
    assert calls == 1


def test_inject_accepts_sequences_as_values() -> None:
    received: list[object] = []

    def injected(*args: object) -> None:
        received.extend(args)

    @inject(injected, values=[1, "two", 3.0])
    def function() -> None:
        pass

    function()
    assert received == [1, "two", 3.0]


def test_inject_copies_values_sequence() -> None:
    values = [1, 2, 3]
    received: list[object] = []

    def injected(*args: object) -> None:
        received.extend(args)

    @inject(injected, values=values)
    def function() -> None:
        pass

    values.append(4)
    function()
    assert received == [1, 2, 3]


def test_inject_returns_function_value() -> None:
    @inject(lambda: None)
    def function() -> str:
        return "value"

    assert function() == "value"


def test_inject_preserves_metadata() -> None:
    @inject(lambda: None)
    def function() -> str:
        """Inject documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Inject documentation."


def test_retry_retries_retryable_error() -> None:
    calls = 0

    @retry(tries=3)
    def function() -> str:
        nonlocal calls
        calls += 1
        if calls < 3:
            raise RetryableError("temporary failure")
        return "success"

    assert function() == "success"
    assert calls == 3


def test_retry_uses_default_after_all_attempts_fail() -> None:
    calls = 0

    @retry(tries=3, default="fallback")
    def function() -> str:
        nonlocal calls
        calls += 1
        raise RetryableError("failure")

    assert function() == "fallback"
    assert calls == 3


def test_retry_raises_last_exception_without_default() -> None:
    calls = 0

    @retry(tries=3)
    def function() -> str:
        nonlocal calls
        calls += 1
        raise RetryableError(f"failure {calls}")

    with pytest.raises(RetryableError, match="failure 3"):
        function()
    assert calls == 3


def test_retry_retries_selected_builtin_exceptions() -> None:
    calls = 0

    @retry(tries=3, exceptions=(TimeoutError, ConnectionError))
    def function() -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise TimeoutError("timeout")
        if calls == 2:
            raise ConnectionError("connection")
        return "success"

    assert function() == "success"
    assert calls == 3


def test_retry_does_not_retry_unselected_exception() -> None:
    calls = 0

    @retry(tries=3)
    def function() -> str:
        nonlocal calls
        calls += 1
        raise ValueError("programming error")

    with pytest.raises(ValueError, match="programming error"):
        function()
    assert calls == 1


def test_retry_counter_is_per_invocation() -> None:
    calls = 0

    @retry(tries=2)
    def function() -> str:
        nonlocal calls
        calls += 1
        raise RetryableError("failure")

    with pytest.raises(RetryableError):
        function()
    with pytest.raises(RetryableError):
        function()
    assert calls == 4


def test_retry_supports_bare_decorator() -> None:
    calls = 0

    @retry
    def function() -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise RetryableError("temporary")
        return "success"

    assert function() == "success"
    assert calls == 2


def test_retry_rejects_zero_tries() -> None:
    with pytest.raises(ValueError, match="tries"):
        retry(tries=0)


def test_retry_rejects_negative_tries() -> None:
    with pytest.raises(ValueError, match="tries"):
        retry(tries=-1)


def test_retry_preserves_metadata() -> None:
    @retry(tries=1)
    def function() -> str:
        """Retry documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Retry documentation."


def test_handle_error_handles_exception(
    capsys: pytest.CaptureFixture[str],
) -> None:
    @handle_error
    def function() -> int:
        raise ValueError("invalid value")

    assert function() is None
    output = capsys.readouterr().out
    assert "Error: invalid value" in output


def test_handle_error_returns_function_value_when_successful() -> None:
    @handle_error
    def function() -> int:
        return 42

    assert function() == 42


def test_handle_error_supports_custom_message(
    capsys: pytest.CaptureFixture[str],
) -> None:
    @handle_error(message="Parse error:")
    def function() -> None:
        raise ValueError("invalid")

    function()
    output = capsys.readouterr().out
    assert "Parse error: invalid" in output


def test_handle_error_handles_only_selected_exceptions() -> None:
    @handle_error(exceptions=ValueError)
    def function() -> None:
        raise TypeError("unexpected")

    with pytest.raises(TypeError, match="unexpected"):
        function()


def test_handle_error_handles_exception_tuple() -> None:
    @handle_error(exceptions=(ValueError, TypeError))
    def function() -> None:
        raise TypeError("handled")

    assert function() is None


def test_handle_error_does_not_handle_unselected_exception() -> None:
    @handle_error(exceptions=ValueError)
    def function() -> None:
        raise RuntimeError("not handled")

    with pytest.raises(RuntimeError, match="not handled"):
        function()


def test_handle_error_supports_bare_decorator() -> None:
    @handle_error
    def function() -> str:
        return "success"

    assert function() == "success"


def test_handle_error_preserves_metadata() -> None:
    @handle_error
    def function() -> str:
        """Error handling documentation."""
        return "value"

    assert function.__name__ == "function"
    assert function.__doc__ == "Error handling documentation."
