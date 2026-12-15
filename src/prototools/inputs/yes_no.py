from collections.abc import Callable
from typing import Any

from ..validators.yes_no import validate_yes_no
from .base import Input


def yes_no_input(
    prompt: str = "> ",
    yes_value: str | None = None,
    no_value: str | None = None,
    sensitive: bool = False,
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
) -> str:
    """Prompt the user to enter a yes/no response interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        yes_value (str | None): Custom value to return for affirmative
            responses. Defaults to ``None``.
        no_value (str | None): Custom value to return for negative
            responses. Defaults to ``None``.
        sensitive (bool): If ``True``, case-sensitive matching is
            enforced. Defaults to ``False``.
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

    Returns:
        str | Any: The validated yes/no string value, blank string, or
        default value.

    Example:
        >>> answer = yes_no_input(prompt="Do you want to proceed? (y/n): ")
    """
    if yes_value is None:
        yes_value = "yes"
    if no_value is None:
        no_value = "no"
    validation = lambda value: validate_yes_no(
        value,
        yes_value=yes_value,
        no_value=no_value,
        sensitive=sensitive,
        blank=blank,
        strip=strip,
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=validation,
    ).get()
