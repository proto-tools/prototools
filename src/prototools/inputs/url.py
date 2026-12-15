from collections.abc import Callable, Sequence
from typing import Any

from ..validators.url import validate_url
from .base import Input


def url_input(
    prompt: str = "> ",
    schemes: tuple[str, ...] = ("http", "https"),
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    allow_regex: Sequence[str] | None = None,
    block_regex: Sequence[str] | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Prompt the user to enter a URL interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        schemes (tuple[str, ...]): Tuple of accepted URL schemes.
            Defaults to ``("http", "https")``.
        default (Any, optional): Default value to return on timeout or
            retry limit. Defaults to ``None``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip
            behavior. Defaults to ``None``.
        allow_regex (Sequence[str] | None): Optional sequence of allowed
            URL regex patterns. Defaults to ``None``.
        block_regex (Sequence[str] | None): Optional sequence of blocked
            URL regex patterns. Defaults to ``None``.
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
        str | Any: The validated URL string, a blank string, or the
        default value.

    Example:
        >>> url = url_input(prompt="Enter website URL: ")
    """
    url_validation = validation or (
        lambda value: validate_url(
            value,
            schemes=schemes,
            allow_regex=allow_regex,
            block_regex=block_regex,
            blank=blank,
            strip=strip,
            exc_msg=exc_msg,
            lang=lang,
        )
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=url_validation,
    ).get()
