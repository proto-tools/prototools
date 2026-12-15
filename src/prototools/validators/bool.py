from .yes_no import YesNoValidator


class BoolValidator(YesNoValidator):
    """Validate a boolean response.

    Args:
        value (str): The value to validate.
        true_value (str): The string representing True. Defaults to
            ``"True"``.
        false_value (str): The string representing False. Defaults to
            ``"False"``.
        sensitive (bool): Whether comparison is case-sensitive. Defaults
            to ``False``.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message. Defaults
            to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = BoolValidator("True")
        >>> validator.validate()
        True
        >>> validator = BoolValidator("", blank=True)
        >>> validator.validate()
        ''
    """

    def __init__(
        self,
        value: str,
        *,
        true_value: str = "True",
        false_value: str = "False",
        sensitive: bool = False,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(
            value,
            yes_value=true_value,
            no_value=false_value,
            sensitive=sensitive,
            blank=blank,
            strip=strip,
            exc_msg=exc_msg,
            lang=lang,
        )

    def validate(self) -> bool | str:
        """Validate and return True, False, or an empty string if blank.

        Returns:
            bool | str: The evaluated boolean result or a blank string.
        """
        result = super().validate()
        if result == "":
            return result
        return result == self.yes_value


def validate_bool(
    value: str,
    *,
    true_value: str = "True",
    false_value: str = "False",
    sensitive: bool = False,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> bool | str:
    """Validate a boolean response conveniently.

    Args:
        value (str): The value to validate.
        true_value (str): The string representing True. Defaults to
            ``"True"``.
        false_value (str): The string representing False. Defaults to
            ``"False"``.
        sensitive (bool): Whether comparison is case-sensitive. Defaults
            to ``False``.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message. Defaults
            to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        bool | str: The evaluated boolean result or a blank string.

    Example:
        >>> validate_bool("False", false_value="False")
        False
    """
    return BoolValidator(
        value,
        true_value=true_value,
        false_value=false_value,
        sensitive=sensitive,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
