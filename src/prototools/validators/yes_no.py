from .base import Validator, ValidatorsException, error_value


class YesNoValidator(Validator):
    """Validate an affirmative or negative response.

    Args:
        value (str): The value to validate.
        yes_value (str): The affirmative target value.
            Defaults to ``"yes"``.
        no_value (str): The negative target value.
            Defaults to ``"no"``.
        sensitive (bool): If ``True``, case-sensitive matching is
            enforced. Defaults to ``False``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = YesNoValidator("y")
        >>> validator.validate()
        'yes'
    """

    def __init__(
        self,
        value: str,
        *,
        yes_value: str = "yes",
        no_value: str = "no",
        sensitive: bool = False,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)
        self.yes_value = yes_value
        self.no_value = no_value
        self.sensitive = sensitive

    def validate_parameters(self) -> None:
        """Validate yes/no validator parameters and constraints.

        Raises:
            ValidatorsException: If parameters have invalid types, are
            empty, or overlap.
        """
        super().validate_parameters()
        if not isinstance(self.sensitive, bool):
            raise ValidatorsException("'sensitive' argument must be a bool")
        self.yes_value = str(self.yes_value)
        self.no_value = str(self.no_value)
        if not self.yes_value:
            raise ValidatorsException("yes_value argument must be a non-empty string")
        if not self.no_value:
            raise ValidatorsException("no_value argument must be a non-empty string")
        if self._normalize(self.yes_value) == self._normalize(self.no_value):
            raise ValidatorsException(
                "yes_value and no_value arguments must be different"
            )
        if self._normalize(self.yes_value[0]) == self._normalize(self.no_value[0]):
            raise ValidatorsException(
                "First character of yes_value and no_value arguments must be different"
            )

    def _normalize(self, value: str) -> str:
        """Normalize a value according to case sensitivity."""
        if self.sensitive:
            return value
        return value.upper()

    def _matches(self, value: str, option: str) -> bool:
        """Return whether value matches an option or its first character."""
        normalized_value = self._normalize(value)
        normalized_option = self._normalize(option)
        return normalized_value in (normalized_option, normalized_option[0])

    def validate(self) -> str | bool:
        """Validate and return the normalized yes/no target value or
        blank string.

        Returns:
            str | bool: The matching target response string (`yes_value`
            or `no_value`) or blank string.

        Raises:
            ValidationException: If the value is not a valid affirmative
            or negative response.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        if self._matches(value, self.yes_value):
            return self.yes_value
        if self._matches(value, self.no_value):
            return self.no_value
        self.fail(
            f"{error_value(value)} is not a valid "
            f"{self.yes_value}/{self.no_value} response"
        )
        raise AssertionError("Unreachable")


def validate_yes_no(
    value: str,
    *,
    yes_value: str = "yes",
    no_value: str = "no",
    sensitive: bool = False,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str | bool:
    """Validate an affirmative or negative response conveniently.

    Args:
        value (str): The value to validate.
        yes_value (str): The affirmative target value.
            Defaults to ``"yes"``.
        no_value (str): The negative target value.
            Defaults to ``"no"``.
        sensitive (bool): If ``True``, case-sensitive matching is
            enforced. Defaults to ``False``.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str | bool: The matching target response string or blank string.

    Example:
        >>> validate_yes_no("yes")
        'yes'
    """
    return YesNoValidator(
        value,
        yes_value=yes_value,
        no_value=no_value,
        sensitive=sensitive,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
