from typing import Any

from .base import Validator


class StringValidator(Validator):
    """Validate and normalize a string value.

    Args:
        value (Any): The value to validate.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip
            behavior. Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = StringValidator("  hello world  ", strip=True)
        >>> validator.validate()
        'hello world'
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
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)

    def validate(self) -> str:
        """Validate and normalize the string value.

        Returns:
            str: The validated and normalized string value.

        Raises:
            ValidationException: If the string fails basic validation
            rules.
        """
        self.validate_parameters()
        _, value = self.preprocess()
        return value


def validate_str(
    value: Any,
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate and normalize a string value conveniently.

    Args:
        value (Any): The value to validate.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip
            behavior. Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str: The validated and normalized string value.

    Example:
        >>> validate_str("  python  ", strip=True)
        'python'
    """
    return StringValidator(
        value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang
    ).validate()
