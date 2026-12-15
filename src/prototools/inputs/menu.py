from collections.abc import Callable, Sequence
from typing import Any

from ..validators.choices import validate_choice
from .base import Input


def menu_input(
    choices: Sequence[str],
    numbers: bool = False,
    letters: bool = False,
    sensitive: bool = False,
    prompt: str = "",
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
) -> str:
    """Prompt the user to select one of the provided menu choices interactively.

    Args:
        choices (Sequence[str]): A sequence of menu option choices.
        numbers (bool): If ``True``, numbers are prepended and accepted
            as index inputs. Defaults to ``False``.
        letters (bool): If ``True``, letters (A, B, C...) are prepended
            and accepted as inputs. Defaults to ``False``.
        sensitive (bool): If ``True``, case-sensitive matching is
            enforced for text choices. Defaults to ``False``.
        prompt (str): The initial prompt text displayed before the
            options list. Defaults to ``""``.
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
        str | Any: The selected choice string (or mapped choice), blank
        string, or default value.

    Example:
        >>> r = menu_input(["Start", "Settings", "Exit"], numbers=True)
    """
    if not prompt:
        prompt = "Select one of the following:\n"
    if numbers:
        options = "\n".join(
            f"{index}. {choice}" for index, choice in enumerate(choices, start=1)
        )
    elif letters:
        options = "\n".join(
            f"{chr(65 + index)}. {choice}" for index, choice in enumerate(choices)
        )
    else:
        options = "\n".join(f"* {choice}" for choice in choices)
    prompt = f"{prompt}{options}\n"
    validation = lambda value: validate_choice(
        value,
        choices=choices,
        sensitive=sensitive,
        letters=letters,
        numbers=numbers,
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
