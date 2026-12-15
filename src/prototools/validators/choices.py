from collections.abc import Sequence
from typing import Any

from .base import ValidationException, Validator, ValidatorsException, error_value
from .number import NumberValidator


class ChoiceValidator(Validator):
    """Validate a value against a sequence of choices.

    Args:
        value (str): The value to validate.
        choices (Sequence[Any]): Allowed collection of choices.
        numbers (bool): Whether numerical indices (1-based) are accepted.
            Defaults to ``False``.
        letters (bool): Whether letter indices (A-Z) are accepted.
            Defaults to ``False``.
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
        >>> validator = ChoiceValidator("apple", choices=["apple", "banana", "orange"])
        >>> validator.validate()
        'apple'
        >>> validator = ChoiceValidator("1", choices=["apple", "banana"], numbers=True)
        >>> validator.validate()
        'apple'
    """

    def __init__(
        self,
        value: str,
        *,
        choices: Sequence[Any],
        numbers: bool = False,
        letters: bool = False,
        sensitive: bool = False,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)
        self.choices = choices
        self.numbers = numbers
        self.letters = letters
        self.sensitive = sensitive

    def validate_parameters(self) -> None:
        """Validate choice validator parameters.

        Raises:
            ValidatorsException: If parameter constraints or duplicate
            rules are violated.
        """
        super().validate_parameters()
        if not isinstance(self.sensitive, bool):
            raise ValidatorsException("'sensitive' argument must be a bool")
        if not isinstance(self.choices, Sequence):
            raise ValidatorsException("'choices' argument must be a sequence")
        if self.blank is False and len(self.choices) < 2:
            raise ValidatorsException(
                "'choices' must have at least two items if 'blank' is False"
            )
        if self.blank is True and len(self.choices) < 1:
            raise ValidatorsException("'choices' must have at least one item")
        if self.letters and len(self.choices) > 26:
            raise ValidatorsException(
                "'letters' cannot be True if there are more than 26 choices"
            )
        if self.numbers and self.letters:
            raise ValidatorsException("'numbers' and 'letters' cannot both be True")
        if len(self.choices) != len(set(self.choices)):
            raise ValidatorsException("Duplicates entries in 'choices'")
        string_choices = [str(choice) for choice in self.choices]
        if len(self.choices) != len(set(self.choices)):
            raise ValidatorsException("Duplicates entries in 'choices'")
        if len(string_choices) != len(set(string_choices)):
            raise ValidatorsException("Duplicates entries in 'choices'")
        if not self.sensitive:
            normalized = [choice.upper() for choice in string_choices]
            if len(normalized) != len(set(normalized)):
                raise ValidatorsException(
                    "Duplicate case-sensitive entries in 'choices'"
                )

    def _string_choices(self) -> list[str]:
        """Return choices converted to strings."""
        return [str(choice) for choice in self.choices]

    def _match_direct(self, value: str, choices: list[str]) -> str | None:
        """Match the value directly against the choices."""
        if value in choices:
            return value
        if not self.sensitive:
            normalized = value.upper()
            for choice in choices:
                if normalized == choice.upper():
                    return choice
        return None

    def _match_number(self, value: str, choices: list[str]) -> str | None:
        """Match the value as a one-based numeric choice."""
        if not self.numbers:
            return None
        try:
            index = NumberValidator(
                value, n_type="int", min=1, max=len(choices)
            ).validate()
        except ValidationException:
            return None
        if not isinstance(index, int):
            return None
        return choices[index - 1]

    def _match_letter(self, value: str, choices: list[str]) -> str | None:
        """Match the value as a letter-based choice."""
        if not self.letters:
            return None
        if len(value) != 1 or not value.isalpha():
            return None
        index = ord(value.upper()) - ord("A")
        if 0 <= index < len(choices):
            return choices[index]
        return None

    def validate(self) -> str:
        """Validate and return the selected choice.

        Returns:
            str: The matched choice value or blank string.

        Raises:
            ValidationException: If the value does not match any valid
            choice.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        choices = self._string_choices()
        result = self._match_direct(value, choices)
        if result is not None:
            return result
        result = self._match_number(value, choices)
        if result is not None:
            return result
        result = self._match_letter(value, choices)
        if result is not None:
            return result
        self.fail(f"{error_value(value)} is not a valid choice")
        raise AssertionError("Unreachable")


def validate_choice(
    value: str,
    choices: Sequence[Any],
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    numbers: bool = False,
    letters: bool = False,
    sensitive: bool = False,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate a value against a sequence of choices conveniently.

    Args:
        value (str): The value to validate.
        choices (Sequence[Any]): Allowed collection of choices.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        numbers (bool): Whether numerical indices (1-based) are accepted.
            Defaults to ``False``.
        letters (bool): Whether letter indices (A-Z) are accepted.
            Defaults to ``False``.
        sensitive (bool): Whether comparison is case-sensitive. Defaults
            to ``False``.
        exc_msg (str | None): Custom validation error message. Defaults
            to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str: The validated choice string.

    Example:
        >>> validate_choice("banana", choices=["apple", "banana", "orange"])
        'banana'
    """
    return ChoiceValidator(
        value,
        choices=choices,
        blank=blank,
        strip=strip,
        numbers=numbers,
        letters=letters,
        sensitive=sensitive,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
