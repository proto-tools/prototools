import datetime
from collections.abc import Sequence

from .base import error_value
from .datetime import DateTimeValidator

DEFAULT_DATE_FORMATS = ("%Y/%m/%d", "%y/%m/%d", "%m/%d/%Y", "%m/%d/%y", "%x")


class DateValidator(DateTimeValidator):
    """Validate a value against a sequence of date formats.

    Args:
        value (str): The value to validate.
        formats (Sequence[str]): Accepted date formats sequence. Defaults
            to ``DEFAULT_DATE_FORMATS``.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message. Defaults
            to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = DateValidator("2026/09/09")
        >>> validator.validate()
        datetime.date(2026, 9, 9)
    """

    def __init__(
        self,
        value: str,
        *,
        formats: Sequence[str] = DEFAULT_DATE_FORMATS,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(
            value, formats=formats, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang
        )

    def validate(self) -> datetime.date | str:  # type: ignore[reportIncompatibleMethodOverride]
        """Validate and return a date or an empty string if blank.

        Returns:
            datetime.date | str: The parsed date object or a blank string.

        Raises:
            ValidationException: If the value does not match any valid
            date format.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        result = self._parse(value)
        if result is not None:
            return result.date()
        self.fail(f"{error_value(value)} is not a valid date")
        raise AssertionError("Unreachable")


def validate_date(
    value: str,
    *,
    formats: Sequence[str] = DEFAULT_DATE_FORMATS,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> datetime.date | str:
    """Validate a date value conveniently.

    Args:
        value (str): The value to validate.
        formats (Sequence[str]): Accepted date formats sequence. Defaults
            to ``DEFAULT_DATE_FORMATS``.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message. Defaults
            to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        datetime.date | str: The parsed date object or a blank string.

    Example:
        >>> validate_date("2026/09/09")
        datetime.date(2026, 9, 9)
    """
    return DateValidator(
        value,
        formats=formats,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
