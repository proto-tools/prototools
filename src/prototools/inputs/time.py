from collections.abc import Callable, Sequence
from datetime import time
from typing import Any

from ..validators.time import DEFAULT_TIME_FORMATS, validate_time
from .base import Input


def time_input(
    prompt: str = "> ",
    formats: Sequence[str] = DEFAULT_TIME_FORMATS,
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
    lang: str = "en",
) -> time | str:
    """Prompt the user to enter a time interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        formats (Sequence[str]): Accepted time formats sequence.
        Defaults to ``DEFAULT_TIME_FORMATS``.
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
        time | str | Any: The validated `datetime.time` object, a blank
        string, or the default value.

    Example:
        >>> t = time_input(prompt="Enter time (HH:MM): ")
    """
    time_validation = validation or (
        lambda value: validate_time(
            value, formats=formats, blank=blank, strip=strip, lang=lang
        )
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=time_validation,
    ).get()
