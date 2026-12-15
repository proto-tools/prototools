import re
from collections.abc import Sequence
from re import Pattern
from typing import Any, Final
from urllib.parse import urlparse

from .base import Validator, ValidatorsException, error_value
from .regex import RegexValidator

URL_REGEX: Final[Pattern[str]] = re.compile(
    r"""(?:[A-Za-z][A-Za-z0-9+.-]*://)?"""
    r"""(?:[^\s/@:]+(?::[^\s/@]*)?@)?"""
    r"""(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}"""
    r"""(?::\d{1,5})?"""
    r"""(?:/[^\s]*)?$"""
)


class UrlValidator(Validator):
    """Validate a URL string.

    Args:
        value (Any): The value to validate.
        schemes (tuple[str, ...]): Accepted URL schemes.
            Defaults to ``("http", "https")``.
        allow_regex (Sequence[str] | None): Optional sequence of allowed
            patterns. Defaults to ``None``.
        block_regex (Sequence[str] | None): Optional sequence of blocked
            patterns. Defaults to ``None``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = UrlValidator("https://example.com")
        >>> validator.validate()
        'https://example.com'
    """

    def __init__(
        self,
        value: Any,
        *,
        schemes: tuple[str, ...] = ("http", "https"),
        allow_regex: Sequence[str] | None = None,
        block_regex: Sequence[str] | None = None,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)
        self.schemes = schemes
        self.allow_regex = allow_regex
        self.block_regex = block_regex

    def validate_parameters(self) -> None:
        """Validate URL-specific parameters.

        Raises:
            ValidatorsException: If schemes or pattern sequences are
            invalid.
        """
        super().validate_parameters()
        if not isinstance(self.schemes, tuple):
            raise ValidatorsException("'schemes' argument must be a tuple")
        if not self.schemes:
            raise ValidatorsException("'schemes' argument must not be empty")
        if any(not isinstance(scheme, str) or not scheme for scheme in self.schemes):
            raise ValidatorsException("'schemes' entries must be non-empty strings")
        RegexValidator(
            self.value,
            URL_REGEX,
            allow_regex=self.allow_regex,
            block_regex=self.block_regex,
            blank=self.blank,
            strip=self.strip,
            exc_msg=self.exc_msg,
            lang=self.lang,
        ).validate_parameters()

    def _validate_regex(self, value: str) -> None:
        """Validate optional allow/block regular expressions."""
        validator = RegexValidator(
            value,
            URL_REGEX,
            allow_regex=self.allow_regex,
            block_regex=self.block_regex,
            blank=True,
            strip=False,
            exc_msg=self.exc_msg,
            lang=self.lang,
        )
        validator.validate_parameters()
        validator._check_allow_regex(value)
        validator._check_block_regex(value)

    def validate(self) -> str:
        """Validate and return the normalized URL string.

        Returns:
            str: The validated URL string or a blank string.

        Raises:
            ValidationException: If the URL format, schemes, or
            constraints are violated.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        self._validate_regex(value)
        if URL_REGEX.fullmatch(value) is None:
            self.fail(f"{error_value(value)} is not a valid URL")
        parsed = urlparse(value)
        allowed_schemes = {scheme.lower() for scheme in self.schemes}
        if not parsed.scheme or parsed.scheme.lower() not in allowed_schemes:
            self.fail(f"{error_value(value)} is not a valid URL")
        if not parsed.netloc:
            self.fail(f"{error_value(value)} is not a valid URL")
        hostname, port = None, None
        try:
            hostname: str | None = parsed.hostname
            port: int | None = parsed.port
        except ValueError:
            self.fail(f"{error_value(value)} is not a valid URL")
        if hostname is None:
            self.fail(f"{error_value(value)} is not a valid URL")
        if port is not None and not 0 <= port <= 65535:
            self.fail(f"{error_value(value)} is not a valid URL")
        return value


def validate_url(
    value: Any,
    *,
    schemes: tuple[str, ...] = ("http", "https"),
    allow_regex: Sequence[str] | None = None,
    block_regex: Sequence[str] | None = None,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate a URL conveniently.

    Args:
        value (Any): The value to validate.
        schemes (tuple[str, ...]): Accepted URL schemes.
            Defaults to ``("http", "https")``.
        allow_regex (Sequence[str] | None): Optional sequence of allowed
            patterns. Defaults to ``None``.
        block_regex (Sequence[str] | None): Optional sequence of blocked
            patterns. Defaults to ``None``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str: The validated URL string.

    Example:
        >>> validate_url("https://www.python.org")
        'https://www.python.org'
    """
    return UrlValidator(
        value,
        schemes=schemes,
        allow_regex=allow_regex,
        block_regex=block_regex,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
