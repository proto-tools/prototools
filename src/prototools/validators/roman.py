from typing import Any

from .base import error_value
from .regex import RegexValidator

ROMAN_REGEX = (
    r"M{0,3}"
    r"(?:CM|CD|D?C{0,3})"
    r"(?:XC|XL|L?X{0,3})"
    r"(?:IX|IV|V?I{0,3})"
)


class RomanValidator(RegexValidator):
    """Validate a Roman numeral string.

    Args:
        value (Any): The value to validate.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = RomanValidator("XIV")
        >>> validator.validate()
        'XIV'
    """

    def __init__(
        self,
        value: Any,
        *,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(
            value, ROMAN_REGEX, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang
        )

    def validate(self) -> str:
        """Validate and return the normalized Roman numeral.

        Returns:
            str: The validated Roman numeral string or blank string.

        Raises:
            ValidationException: If the value is not a valid Roman
            numeral.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        pattern = self._compile(self.regex, self.flags)
        if pattern.fullmatch(value) is None or not value:
            self.fail(f"{error_value(value)} is not a valid Roman numeral")
        return value


def validate_roman(
    value: Any,
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate a Roman numeral conveniently.

    Args:
        value (Any): The value to validate.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str: The validated Roman numeral string.

    Example:
        >>> validate_roman("MCMXCIV")
        'MCMXCIV'
    """
    return RomanValidator(
        value,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
