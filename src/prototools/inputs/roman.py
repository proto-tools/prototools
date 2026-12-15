from collections.abc import Callable
from typing import Any

from ..validators.roman import validate_roman
from .base import Input


def roman_input(
    prompt: str = "> ",
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Prompt the user to enter a Roman numeral interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        default (Any, optional): Default value to return on timeout or
            retry limit. Defaults to ``None``.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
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
        str | Any: The validated Roman numeral string, a blank string,
        or the default value.

    Example:
        >>> numeral = roman_input(prompt="Enter Roman numeral: ")
    """
    roman_validation = validation or (
        lambda value: validate_roman(
            value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang
        )
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=roman_validation,
    ).get()
