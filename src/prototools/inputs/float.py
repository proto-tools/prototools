from collections.abc import Callable
from typing import Any

from ..validators import validate_float
from .base import Input


def float_input(
    prompt: str = "> ",
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    min: float | None = None,
    max: float | None = None,
    lt: float | None = None,
    gt: float | None = None,
) -> float:
    """Prompt the user to enter a floating-point number interactively.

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
        min (float | None): Minimum allowed value (inclusive).
            Defaults to ``None``.
        max (float | None): Maximum allowed value (inclusive).
            Defaults to ``None``.
        lt (float | None): Exclusive upper bound.
            Defaults to ``None``.
        gt (float | None): Exclusive lower bound.
            Defaults to ``None``.

    Returns:
        float | Any: The validated floating-point number, a blank string,
        or the default value.

    Example:
        >>> price = float_input(prompt="Enter price: ", min=0.0)
    """
    validation = lambda value: validate_float(
        value, min=min, max=max, lt=lt, gt=gt, blank=blank, strip=strip
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=validation,
    ).get()
