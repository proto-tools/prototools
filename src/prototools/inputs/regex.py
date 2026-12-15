from collections.abc import Callable, Sequence
from re import Pattern
from typing import Any

from ..validators.regex import validate_regex
from .base import Input


def regex_input(
    regex: str | Pattern[str],
    prompt: str = "> ",
    default: Any = None,
    flags: int = 0,
    blank: bool = False,
    strip: str | bool | None = None,
    allow_regex: Sequence[str | Pattern[str]] | None = None,
    block_regex: (
        Sequence[str | Pattern[str] | tuple[str | Pattern[str], str]] | None
    ) = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Prompt the user to enter a value matching a regular expression interactively.

    Args:
        regex (str | Pattern[str]): The target regular expression
            pattern to match.
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        default (Any, optional): Default value to return on timeout or
            retry limit. Defaults to ``None``.
        flags (int): Regular expression compilation flags.
            Defaults to ``0``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        allow_regex (Sequence[str | Pattern[str]] | None): Optional
            sequence of allowed patterns. Defaults to ``None``.
        block_regex (Sequence[str | Pattern[str] | tuple[str | Pattern[str], str]] | None):
            Optional blocked patterns. Defaults to ``None``.
        timeout (float | None): Time in seconds to enter input.
            Defaults to ``None``.
        limit (int | None): Number of tries to enter a valid input.
            Defaults to ``None``.
        function (Callable[[Any], Any] | None): Optional input
            transformation function. Defaults to ``None``.
        validation (Callable[[Any], Any] | None): Custom validation
            function overriding default. Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str | Any: The validated regex-matching string, a blank string,
        or the default value.

    Example:
        >>> code = regex_input(r"^[A-Z]{3}-\\d{4}$", prompt="Enter code: ")
    """
    validation = lambda value: validate_regex(
        value,
        regex,
        flags=flags,
        blank=blank,
        strip=strip,
        allow_regex=allow_regex,
        block_regex=block_regex,
        exc_msg=exc_msg,
        lang=lang,
    )

    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=validation,
    ).get()
