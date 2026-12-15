from typing import Any

from .base import error_value
from .regex import RegexValidator

EMAIL_REGEX = (
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)


class EmailValidator(RegexValidator):
    """Validate an email address.

    Args:
        value (Any): The value to validate.
        allow_regex (str | None): Optional additional regex pattern
            required to match. Defaults to ``None``.
        block_regex (str | None): Optional regex pattern forbidden from
            matching. Defaults to ``None``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = EmailValidator("user@example.com")
        >>> validator.validate()
        'user@example.com'
    """

    def __init__(
        self,
        value: Any,
        *,
        allow_regex=None,
        block_regex=None,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(
            value,
            EMAIL_REGEX,
            blank=blank,
            strip=strip,
            allow_regex=allow_regex,
            block_regex=block_regex,
            exc_msg=exc_msg,
            lang=lang,
        )

    def validate(self) -> str:
        """Validate and return the normalized email address.

        Returns:
            str: The validated email address string or blank string.

        Raises:
            ValidationException: If the email format is invalid or
            violates match filters.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        self._check_allow_regex(value)
        self._check_block_regex(value)
        pattern = self._compile(self.regex, self.flags)
        if pattern.fullmatch(value) is None:
            self.fail(f"{error_value(value)} is not a valid email address")
        return value


def validate_email(
    value: Any,
    *,
    allow_regex=None,
    block_regex=None,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate an email address conveniently.

    Args:
        value (Any): The value to validate.
        allow_regex (str | None): Optional additional regex pattern
            required to match. Defaults to ``None``.
        block_regex (str | None): Optional regex pattern forbidden from
            matching. Defaults to ``None``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str: The validated email address string.

    Example:
        >>> validate_email("test@domain.org")
        'test@domain.org'
    """
    return EmailValidator(
        value,
        allow_regex=allow_regex,
        block_regex=block_regex,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
