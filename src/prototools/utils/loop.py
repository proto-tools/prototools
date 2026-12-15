from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any

from ..inputs.bool import bool_input
from ..validators.base import ValidatorsException

_CONFIRM_PROMPTS: dict[str, tuple[str, str, str]] = {
    "en": ("Continue? (y/n): ", "y", "n"),
    "es": ("¿Continuar? (s/n): ", "s", "n"),
}

_RECOVERABLE_ERRORS: tuple[type[Exception], ...] = (
    ValueError,
    TypeError,
    RuntimeError,
    OSError,
    ValidatorsException,
)


def _default_continue(lang: str = "en") -> bool:
    """Prompt the user via :func:`bool_input` to continue or stop a loop.

    Args:
        lang (str): Language code for the confirmation prompt
            (``"en"`` or ``"es"``). Falls back to ``"en"`` if
            unsupported. Defaults to ``"en"``.

    Returns:
        bool: ``True`` if the user enters the affirmative response for the
        selected language, ``False`` otherwise or on fallback default.
    """
    resolved_lang = lang if lang in _CONFIRM_PROMPTS else "en"
    prompt, true_val, false_val = _CONFIRM_PROMPTS[resolved_lang]
    return bool(
        bool_input(
            prompt=prompt, true_value=true_val, false_value=false_val, default=False
        )
    )


def main_loop(
    function: Callable[..., Any],
    args: Sequence[Any] = (),
    kwargs: Mapping[str, Any] | None = None,
    should_continue: Callable[[], bool] | None = None,
    *,
    lang: str = "en",
) -> Any:
    """Execute ``function`` repeatedly until ``should_continue`` returns ``False``.

    Runs ``function`` with ``args`` and ``kwargs`` on each iteration.
    Recoverable exceptions listed in ``_RECOVERABLE_ERRORS`` are printed
    without aborting the loop, while ``KeyboardInterrupt`` is always
    re-raised.

    Args:
        function (Callable[..., Any]): Callable executed on each
            iteration of the loop.
        args (Sequence[Any]): Positional arguments forwarded to
            ``function``. Defaults to ``()``.
        kwargs (Mapping[str, Any] | None): Keyword arguments forwarded
            to ``function``. Defaults to ``None``.
        should_continue (Callable[[], bool] | None): Zero-argument
            predicate evaluated after each successful execution; returning
            ``False`` terminates the loop. When ``None``, prompts the
            user interactively via :func:`_default_continue`. Defaults to
            ``None``.
        lang (str): Language code (``"en"`` or ``"es"``) used by the
            default confirmation prompt when ``should_continue`` is
            ``None``. Defaults to ``"en"``.

    Returns:
        Any: Result returned by the last execution of ``function``, or
        ``None`` if ``function`` never completed an iteration.

    Raises:
        KeyboardInterrupt: Propagated immediately when the user
            interrupts execution.
    """
    resolved_kwargs: dict[str, Any] = dict(kwargs) if kwargs is not None else {}
    continuation: Callable[[], bool] = (
        (lambda: _default_continue(lang))
        if should_continue is None
        else should_continue
    )
    result: Any = None
    while True:
        try:
            result = function(*args, **resolved_kwargs)
            if not continuation():
                break
        except KeyboardInterrupt:
            raise
        except _RECOVERABLE_ERRORS as exc:
            print(exc)
    return result
