from unittest.mock import patch

import pytest

from prototools.utils.loop import main_loop


def test_main_loop_runs_until_should_continue_returns_false():
    calls = 0
    decisions = iter([True, True, False])

    def work() -> str:
        nonlocal calls
        calls += 1
        return f"run-{calls}"

    result = main_loop(work, should_continue=lambda: next(decisions))

    assert calls == 3
    assert result == "run-3"


def test_main_loop_passes_args_and_kwargs():
    received: list[tuple[tuple[object, ...], dict[str, object]]] = []
    decisions = iter([True, False])

    def action(a: int, b: int, *, multiplier: int = 1) -> int:
        received.append(((a, b), {"multiplier": multiplier}))
        return (a + b) * multiplier

    result = main_loop(
        action,
        args=(2, 3),
        kwargs={"multiplier": 4},
        should_continue=lambda: next(decisions),
    )

    assert result == 20
    assert len(received) == 2
    assert received[0] == ((2, 3), {"multiplier": 4})


def test_main_loop_default_continuation_uses_bool_input():
    decisions = iter([True, False])

    with patch(
        "prototools.utils.loop.bool_input", side_effect=lambda **_: next(decisions)
    ) as mock_bool:
        result = main_loop(lambda: "ok")

    assert result == "ok"
    assert mock_bool.call_count == 2
    assert mock_bool.call_args_list[0].kwargs["true_value"] == "y"
    assert mock_bool.call_args_list[0].kwargs["false_value"] == "n"


def test_main_loop_spanish_prompt_and_fallback_lang():
    with patch("prototools.utils.loop.bool_input", return_value=False) as mock_bool:
        main_loop(lambda: None, lang="es")

    assert mock_bool.call_args.kwargs["true_value"] == "s"
    assert mock_bool.call_args.kwargs["false_value"] == "n"

    with patch("prototools.utils.loop.bool_input", return_value=False) as mock_fallback:
        main_loop(lambda: None, lang="fr")

    assert mock_fallback.call_args.kwargs["true_value"] == "y"
    assert mock_fallback.call_args.kwargs["false_value"] == "n"


def test_main_loop_prints_exception_and_continues(capsys: pytest.CaptureFixture[str]):
    attempts = 0
    decisions = iter([False])

    def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise ValueError("temporary failure")
        return "recovered"

    result = main_loop(flaky, should_continue=lambda: next(decisions))
    captured = capsys.readouterr()

    assert attempts == 2
    assert result == "recovered"
    assert "temporary failure" in captured.out


def test_main_loop_propagates_keyboard_interrupt():
    def interrupt() -> None:
        raise KeyboardInterrupt()

    with pytest.raises(KeyboardInterrupt):
        main_loop(interrupt, should_continue=lambda: True)
