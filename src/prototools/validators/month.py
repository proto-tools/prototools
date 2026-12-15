from ..core.constants import MESES, MONTHS
from .base import Validator


class MonthValidator(Validator):
    """Validate a month name.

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
        >>> validator = MonthValidator("January")
        >>> validator.validate()
        'January'
        >>> validator_es = MonthValidator("Enero", lang="es")
        >>> validator_es.validate()
        'Enero'
    """

    def __init__(
        self,
        value: str,
        *,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)

    def validate(self) -> str:
        """Validate and return the month name.

        Returns:
            str: The validated month name string or blank string.

        Raises:
            ValidationException: If the month name is not valid for the
            selected language.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        months = MESES if self.lang == "es" else MONTHS
        if value not in months:
            self.fail(f"{value} is not a valid month")
        return value


def validate_month(
    value: str,
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate a month name conveniently.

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
        str: The validated month name string.

    Example:
        >>> validate_month("February")
        'February'
    """
    return MonthValidator(
        value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang
    ).validate()
