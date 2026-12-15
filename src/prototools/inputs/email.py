from collections.abc import Callable, Sequence
from typing import Any

from ..validators.email import validate_email
from .base import Input


def email_input(
    prompt: str = "> ",
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    allow_regex: Sequence[str] | None = None,
    block_regex: Sequence[str] | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
    lang: str = "en",
) -> str:
    """Prompt the user to enter an email address interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        default (Any, optional): Default value to return on timeout or
            retry limit. Defaults to ``None``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        timeout (float | None): Time in seconds to enter input.
            Defaults to ``None``.
        limit (int | None): Number of tries to enter a valid input.
            Defaults to ``None``.
        allow_regex (Sequence[str] | None): Optional sequence of allowed
            email regex patterns. Defaults to ``None``.
        block_regex (Sequence[str] | None): Optional sequence of blocked
            email regex patterns. Defaults to ``None``.
        function (Callable[[Any], Any] | None): Optional input
            transformation function. Defaults to ``None``.
        validation (Callable[[Any], Any] | None): Custom validation
            function overriding default. Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str | Any: The validated email address string, a blank string,
        or the default value.

    Example:
        >>> email = email_input(prompt="Enter your email: ")
    """
    email_validation = validation or (
        lambda value: validate_email(
            value,
            blank=blank,
            strip=strip,
            allow_regex=allow_regex,
            block_regex=block_regex,
            lang=lang,
        )
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=email_validation,
    ).get()
