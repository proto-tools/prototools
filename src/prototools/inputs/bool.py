from collections.abc import Callable
from typing import Any

from ..validators.bool import validate_bool
from .base import Input


def bool_input(
    prompt: str = "> ",
    true_value: str | None = None,
    false_value: str | None = None,
    sensitive: bool = False,
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
) -> bool:
    """Prompt the user to enter a True/False response interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        true_value (str | None): Custom string representing ``True``.
            Defaults to ``"True"``.
        false_value (str | None): Custom string representing False.
            Defaults to ``"False"``.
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

    Returns:
        bool | Any: The validated boolean response or the default value.

    Example:
        >>> r = bool_input("Confirm (y/n)? ", true_value="y", false_value="n")
    """
    resolved_true = "True" if true_value is None else true_value
    resolved_false = "False" if false_value is None else false_value
    validation = lambda value: validate_bool(
        value,
        true_value=resolved_true,
        false_value=resolved_false,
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
