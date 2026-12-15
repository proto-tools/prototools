from typing import Any

from ..utils.format import strip_string

MAX_ERROR = 50
_SUPPORTED_LANGS = ("en", "es")

MESSAGES: dict[str, dict[str, str]] = {
    "blank": {
        "en": "Blank values are not allowed",
        "es": "No se permiten valores en blanco",
    },
    "blank_type": {
        "en": "'blank' argument must be a bool",
        "es": "El argumento 'blank' debe ser de tipo bool",
    },
    "strip_type": {
        "en": "'strip' argument must be a bool, str or None",
        "es": "El argumento 'strip' debe ser de tipo bool, str o None",
    },
}


class ValidatorsException(Exception):
    """Base exception for the validators package."""


class ValidationException(ValidatorsException):
    """Raised when a value fails validation."""


class TimeoutException(ValidatorsException):
    """Raised when validation times out."""


class RetryLimitException(ValidatorsException):
    """Raised when the retry limit is exceeded."""


def error_value(value: Any, *, limit: int = MAX_ERROR) -> str:
    """Return a string representation truncated to a safe length.

    Args:
        value (Any): The value to format as a truncated string.
        limit (int): Maximum safe length limit. Defaults to ``MAX_ERROR``.

    Returns:
        str: The string representation, truncated with an ``ellipsis``
        if it exceeds the limit.
    """
    value = str(value)
    if len(value) > limit:
        return f"{value[:limit]}..."
    return value


def raise_validation(message: str, custom_message: str | None = None) -> None:
    """Raise a validation exception.

    Args:
        message (str): Standard fallback validation error message.
        custom_message (str | None): Custom message to prioritize.
            Defaults to ``None``.

    Raises:
        ValidationException: Always raised with either the custom or
        standard message.
    """
    raise ValidationException(custom_message or message)


def _(key: str, *, lang: str = "en") -> str:
    """Return a localized validator message.

    Args:
        key (str): The translation message key.
        lang (str): Language code (``"en"`` or ``"es"``). Defaults to
            ``"en"``.

    Returns:
        str: The localized error message string.

    Raises:
        KeyError: If ``key`` is not defined in ``MESSAGES``.
    """
    if key not in MESSAGES:
        raise KeyError(f"Unknown validator message key: {key!r}")
    resolved_lang = lang if lang in _SUPPORTED_LANGS else "en"
    return MESSAGES[key][resolved_lang]


class Validator:
    """Base validator providing common input handling.

    Args:
        value (Any): A value to validate.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): If ``None``, whitespace is stripped
            from value. If ``str``, the characters in it are stripped.
            If ``False``, nothing is stripped. Defaults to ``None``.
        exc_msg (str | None): Custom message to use in the raised
            ``ValidatorsException``. Defaults to ``None``.
        lang (str): Language code for default error messages.
            Defaults to ``"en"``.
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
        self.value = value
        self.blank = blank
        self.strip = strip
        self.exc_msg = exc_msg
        self.lang = lang

    def validate_parameters(self) -> None:
        """Validate common validator parameters.

        Raises:
            ValidatorsException: If ``blank`` or ``strip`` have invalid
            data types.
        """
        if not isinstance(self.blank, bool):
            raise ValidatorsException(_("blank_type", lang=self.lang))
        if not isinstance(self.strip, (bool, str, type(None))):
            raise ValidatorsException(_("strip_type", lang=self.lang))

    def normalize(self) -> str:
        """Convert the input to a normalized string.

        Returns:
            str: Normalized string representation of the input value.
        """
        return strip_string(str(self.value), self.strip)

    def preprocess(self) -> tuple[bool, str]:
        """Normalize the input and handle blank values.

        Returns:
            tuple[bool, str]: A tuple containing whether validation can
            return immediately and the normalized value.

        Raises:
            ValidationException: If the value is blank and ``blank`` is
            ``False``.
        """
        value = self.normalize()
        if value == "":
            if not self.blank:
                self.fail(_("blank", lang=self.lang))
            return True, value
        return False, value

    def fail(self, message: str) -> None:
        """Raise a validation exception.

        Args:
            message (str): The validation error message.

        Raises:
            ValidationException: Raised via :func:`raise_validation`.
        """
        raise_validation(message, self.exc_msg)
