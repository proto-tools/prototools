from collections.abc import Callable, Sequence
from typing import Any

from ..validators.choices import validate_choice
from .base import Input


def choice_input(
    choices: Sequence[str],
    sensitive: bool = False,
    prompt: str = "",
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
) -> str:
    """Prompt the user to select one of the provided choices interactively.

    Args:
        choices (Sequence[str]): A sequence of valid choice options.
        sensitive (bool): If ``True``, case-sensitive matching is
            enforced. Defaults to ``False``.
        prompt (str): The prompt string displayed to the user. If empty,
            a default prompt listing the choices is generated.
            Defaults to ``""``.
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
        function (Callable[[Any], Any] | None): Optional input
            transformation function. Defaults to ``None``.

    Returns:
        str | Any: The validated choice string or the default value.

    Example:
        >>> r = choice_input(["apple", "banana", "cherry"], prompt="Pick: ")
    """
    if not prompt:
        prompt = f"Select one of: {', '.join(choices)}\n"
    validation = lambda value: validate_choice(
        value,
        choices=choices,
        sensitive=sensitive,
        letters=False,
        numbers=False,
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
