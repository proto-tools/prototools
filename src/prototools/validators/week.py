from ..core.constants import DAYS, DIAS
from .base import Validator


class WeekValidator(Validator):
    """Validate a weekday name.

    Args:
        value (str): The value to validate.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code (e.g., ``"en"`` or ``"es"``).
            Defaults to ``"en"``.

    Example:
        >>> validator = WeekValidator("Monday")
        >>> validator.validate()
        'Monday'
        >>> validator_es = WeekValidator("Lunes", lang="es")
        >>> validator_es.validate()
        'Lunes'
    """

    def validate(self) -> str:
        """Validate and return the weekday name.

        Returns:
            str: The validated weekday name string or blank string.

        Raises:
            ValidationException: If the weekday name is not valid for
            the selected language.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        days = DIAS if self.lang == "es" else DAYS
        if value not in days:
            self.fail(f"{value} is not a valid weekday")
        return value


def validate_week(
    value: str,
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate a weekday name conveniently.

    Args:
        value (str): The value to validate.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code (e.g., ``"en"`` or ``"es"``).
            Defaults to ``"en"``.

    Returns:
        str: The validated weekday name string.

    Example:
        >>> validate_week("Wednesday")
        'Wednesday'
    """
    return WeekValidator(
        value,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
