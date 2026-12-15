from collections.abc import Callable
from typing import Any

from ..validators.week import validate_week
from .base import Input


def week_input(
    prompt: str = "> ",
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
    lang: str = "en",
) -> str:
    """Prompt the user to enter a weekday interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        default (Any, optional): Default value to return on timeout or
            retry limit. Defaults to ``None``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip
            behavior. Defaults to ``None``.
        timeout (float | None): Time in seconds to enter input.
            Defaults to ``None``.
        limit (int | None): Number of tries to enter a valid input.
            Defaults to ``None``.
        function (Callable[[Any], Any] | None): Optional input
            transformation function. Defaults to ``None``.
        validation (Callable[[Any], Any] | None): Custom validation
            function overriding default. Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str | Any: The validated weekday string, a blank string, or the
        default value.

    Example:
        >>> day = week_input(prompt="Enter weekday: ")
    """
    week_validation = validation or (
        lambda value: validate_week(value, blank=blank, strip=strip, lang=lang)
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=week_validation,
    ).get()
