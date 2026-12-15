from collections.abc import Callable, Sequence
from datetime import date
from typing import Any

from ..validators.date import DEFAULT_DATE_FORMATS, validate_date
from .base import Input


def date_input(
    prompt: str = "> ",
    formats: Sequence[str] = DEFAULT_DATE_FORMATS,
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
    lang: str = "en",
) -> date | str:
    """Prompt the user to enter a date interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        formats (Sequence[str]): Accepted date formats sequence.
            Defaults to ``DEFAULT_DATE_FORMATS``.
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
        validation (Callable[[Any], Any] | None): Custom validation
            function overriding default. Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        date | str | Any: The validated `datetime.date` object, blank
        string, or default value.

    Example:
        >>> r = date_input(prompt="Enter date (YYYY-MM-DD): ")
    """
    date_validation = validation or (
        lambda value: validate_date(
            value, formats=formats, blank=blank, strip=strip, lang=lang
        )
    )
    return Input(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=date_validation,
    ).get()


def date_input_dmy(
    prompt: str = "> ",
    formats: Sequence[str] = ("%d/%m/%Y", "%x"),
    to_str: bool = True,
    default: Any = None,
    blank: bool = False,
    strip: str | bool | None = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
    lang: str = "en",
) -> date | str:
    """Prompt the user to enter a day/month/year date interactively.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"> "``.
        formats (Sequence[str]): Accepted date formats sequence.
            Defaults to ``("%d/%m/%Y", "%x")``.
        to_str (bool): If ``True``, converts the returned `date` object
            back to a formatted string. Defaults to ``True``.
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
        validation (Callable[[Any], Any] | None): Custom validation function
            overriding default. Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        date | str | Any: The validated date formatted as string
        ``"DD/MM/YYYY"``, a date object, or default.

    Example:
        >>> r = date_input_dmy(prompt="Enter date (DD/MM/YYYY): ")
    """
    result = date_input(
        prompt=prompt,
        formats=formats,
        default=default,
        blank=blank,
        strip=strip,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=validation,
        lang=lang,
    )
    if to_str and isinstance(result, date):
        return result.strftime("%d/%m/%Y")
    return result
