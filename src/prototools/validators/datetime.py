import datetime
import time
from collections.abc import Sequence

from .base import Validator, ValidatorsException, error_value

DEFAULT_DATETIME_FORMATS = (
    "%Y/%m/%d %H:%M:%S",
    "%y/%m/%d %H:%M:%S",
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%y %H:%M:%S",
    "%x %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%y/%m/%d %H:%M",
    "%m/%d/%Y %H:%M",
    "%m/%d/%y %H:%M",
    "%x %H:%M",
)


class DateTimeValidator(Validator):
    """Validate a value against a sequence of ``datetime`` formats.

    Args:
        value (str): The value to validate.
        formats (Sequence[str]): Accepted ``datetime`` formats sequence.
            Defaults to ``DEFAULT_DATETIME_FORMATS``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = DateTimeValidator("2026/09/09 12:20:52")
        >>> validator.validate()
        datetime.datetime(2026, 9, 9, 12, 20, 52)
    """

    def __init__(
        self,
        value: str,
        *,
        formats: Sequence[str] = DEFAULT_DATETIME_FORMATS,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)
        self.formats = formats

    def validate_parameters(self) -> None:
        """Validate datetime validator parameters.

        Raises:
            ValidatorsException: If formats is not a sequence of strings
            or contains invalid ``strftime`` formats.
        """
        super().validate_parameters()
        if isinstance(self.formats, str) or not isinstance(self.formats, Sequence):
            raise ValidatorsException(
                "'formats' argument must be a non-str sequence of "
                "strftime format strings"
            )
        for time_format in self.formats:
            if not isinstance(time_format, str):
                raise ValidatorsException(
                    "'formats' argument must be a non-str sequence of "
                    "strftime format strings"
                )
            try:
                time.strftime(time_format)
            except (ValueError, TypeError):
                raise ValidatorsException(
                    "'formats' argument contains invalid strftime format strings"
                )

    def _parse(self, value: str) -> datetime.datetime | None:
        """Parse a value using the configured formats."""
        for time_format in self.formats:
            try:
                return datetime.datetime.strptime(value, time_format)
            except ValueError:
                continue
        return None

    def validate(self) -> datetime.datetime | str:
        """Validate and return a ``datetime`` object or an empty string
        if blank.

        Returns:
            datetime.datetime | str: The parsed ``datetime`` object or a
            blank string.

        Raises:
            ValidationException: If the value does not match any valid
            ``datetime`` format.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        result = self._parse(value)
        if result is not None:
            return result
        self.fail(f"{error_value(value)} is not a valid datetime")
        raise AssertionError("Unreachable")


def validate_datetime(
    value: str,
    *,
    formats: Sequence[str] = DEFAULT_DATETIME_FORMATS,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> datetime.datetime | str:
    """Validate a datetime value conveniently.

    Args:
        value (str): The value to validate.
        formats (Sequence[str]): Accepted ``datetime`` formats sequence.
            Defaults to ``DEFAULT_DATETIME_FORMATS``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        datetime.datetime | str: The parsed ``datetime`` object or a
        blank string.

    Example:
        >>> validate_datetime("2026/09/09 12:20:52")
        datetime.datetime(2026, 9, 9, 12, 20, 52)
    """
    return DateTimeValidator(
        value,
        formats=formats,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
