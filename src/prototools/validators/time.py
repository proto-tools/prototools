import datetime
from collections.abc import Sequence

from .base import error_value
from .datetime import DateTimeValidator

DEFAULT_TIME_FORMATS = ("%H:%M:%S", "%H:%M", "%X")


class TimeValidator(DateTimeValidator):
    """Validate a value against a sequence of time formats.

    Args:
        value (str): The value to validate.
        formats (Sequence[str]): Accepted time formats sequence.
            Defaults to ``DEFAULT_TIME_FORMATS``.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = TimeValidator("12:30:00")
        >>> validator.validate()
        datetime.time(12, 30, 0)
    """

    def __init__(
        self,
        value: str,
        *,
        formats: Sequence[str] = DEFAULT_TIME_FORMATS,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(
            value, formats=formats, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang
        )

    def validate(self) -> datetime.time | str:  # type: ignore[reportIncompatibleMethodOverride]
        """Validate and return a time object or an empty string if blank.

        Returns:
            datetime.time | str: The parsed time object or a blank
                string.

        Raises:
            ValidationException: If the value does not match any valid
            time format.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        result = self._parse(value)
        if result is not None:
            return result.time()
        self.fail(f"{error_value(value)} is not a valid time")
        raise AssertionError("Unreachable")


def validate_time(
    value: str,
    *,
    formats: Sequence[str] = DEFAULT_TIME_FORMATS,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> datetime.time | str:
    """Validate a time value conveniently.

    Args:
        value (str): The value to validate.
        formats (Sequence[str]): Accepted time formats sequence.
            Defaults to ``DEFAULT_TIME_FORMATS``.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        datetime.time | str: The parsed time object or a blank string.

    Example:
        >>> validate_time("12:30:00")
        datetime.time(12, 30, 0)
    """
    return TimeValidator(
        value, formats=formats, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang
    ).validate()
