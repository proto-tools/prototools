from typing import Literal

from .base import Validator, ValidatorsException, error_value

NumberType = Literal["num", "int", "float"]


def _validate_range_parameters(
    *,
    minimum: float | None,
    maximum: float | None,
    less_than: float | None,
    greater_than: float | None,
) -> None:
    """Validate numeric range parameters.

    Args:
        minimum (float | None): Minimum allowed value (inclusive).
        maximum (float | None): Maximum allowed value (inclusive).
        less_than (float | None): Upper exclusive bound.
        greater_than (float | None): Lower exclusive bound.

    Raises:
        ValidatorsException: If parameter types or range logic
        constraints are violated.
    """
    values = {"min": minimum, "max": maximum, "lt": less_than, "gt": greater_than}
    for name, value in values.items():
        if not isinstance(value, (int, float, type(None))):
            raise ValidatorsException(f"'{name}' argument must be int, float, or None")
    if minimum is not None and greater_than is not None:
        raise ValidatorsException(
            "Only one argument for 'min' or 'gt' can be passed, not both"
        )
    if maximum is not None and less_than is not None:
        raise ValidatorsException(
            "Only one argument for 'max' or 'lt' can be passed, not both"
        )
    if minimum is not None and maximum is not None and minimum > maximum:
        raise ValidatorsException(
            "The 'min' argument must be less than or equal to 'max' argument"
        )
    if minimum is not None and less_than is not None and minimum >= less_than:
        raise ValidatorsException("The 'min' argument must be less than 'lt' argument")
    if maximum is not None and greater_than is not None and maximum <= greater_than:
        raise ValidatorsException(
            "The 'max' argument must be greater than 'gt' argument"
        )


class NumberValidator(Validator):
    """Validate and convert numeric values.

    Args:
        value (str): The value to validate.
        n_type (NumberType): The numeric type target (``"num"``,
            ``"int"``, or ``"float"``). Defaults to ``"num"``.
        min (float | None): Minimum allowed value (inclusive). Defaults
            to ``None``.
        max (float | None): Maximum allowed value (inclusive). Defaults
            to ``None``.
        lt (float | None): Upper exclusive bound. Defaults to ``None``.
        gt (float | None): Lower exclusive bound. Defaults to ``None``.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = NumberValidator("42", n_type="int", min=1, max=100)
        >>> validator.validate()
        42
    """

    def __init__(
        self,
        value: str,
        *,
        n_type: NumberType = "num",
        min: float | None = None,
        max: float | None = None,
        lt: float | None = None,
        gt: float | None = None,
        blank: bool = False,
        strip: str | bool | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)
        self.n_type = n_type
        self.min = min
        self.max = max
        self.lt = lt
        self.gt = gt

    def validate_parameters(self) -> None:
        """Validate common and numeric parameters.

        Raises:
            ValidatorsException: If numeric type or range boundaries are
            invalid.
        """
        super().validate_parameters()
        if self.n_type not in ("num", "int", "float"):
            raise ValidatorsException(
                "'n_type' must be one of 'num', 'int', or 'float'"
            )
        _validate_range_parameters(
            minimum=self.min,
            maximum=self.max,
            less_than=self.lt,
            greater_than=self.gt,
        )

    def _convert(self, value: str) -> int | float:
        """Convert a normalized string to the requested numeric type."""
        if self.n_type == "float":
            return self._convert_float(value)
        if self.n_type == "int":
            return self._convert_int(value)
        return self._convert_number(value)

    @staticmethod
    def _convert_float(value: str) -> float:
        """Convert a value to float."""
        try:
            return float(value)
        except ValueError:
            raise ValueError(f"{error_value(value)} is not a float") from None

    @staticmethod
    def _convert_int(value: str) -> int:
        """Convert a value to an integer."""
        try:
            numeric_value = float(value)
        except ValueError:
            raise ValueError(f"{error_value(value)} is not an integer") from None
        if numeric_value % 1 != 0:
            raise ValueError(f"{error_value(value)} is not an integer")
        return int(numeric_value)

    @staticmethod
    def _convert_number(value: str) -> int | float:
        """Convert a value to int or float depending on its representation."""
        try:
            if "." in value:
                return float(value)
            return int(value)
        except ValueError:
            raise ValueError(f"{error_value(value)} is not a number") from None

    def _validate_range(self, value: float) -> None:
        """Validate the converted value against its configured range."""
        if self.min is not None and value < self.min:
            raise ValueError(f"Number must be at minimum {self.min}")
        if self.max is not None and value > self.max:
            raise ValueError(f"Number must be at maximum {self.max}")
        if self.lt is not None and value >= self.lt:
            raise ValueError(f"Number must be less than {self.lt}")
        if self.gt is not None and value <= self.gt:
            raise ValueError(f"Number must be greater than {self.gt}")

    def validate(self) -> int | float | str:
        """Validate and convert the value.

        Returns:
            int | float | str: The converted numeric value or blank string.

        Raises:
            ValidationException: If conversion fails or boundaries are
            violated.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        numeric_value: int | float = 0
        try:
            numeric_value = self._convert(value)
            self._validate_range(numeric_value)
        except ValueError as exc:
            self.fail(str(exc))
        return numeric_value


def validate_number(
    value: str,
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    n_type: NumberType = "num",
    min: float | None = None,
    max: float | None = None,
    lt: float | None = None,
    gt: float | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> int | float | str:
    """Validate and convert a numeric value conveniently.

    Args:
        value (str): The value to validate.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        n_type (NumberType): The numeric type target. Defaults to
            ``"num"``.
        min (float | None): Minimum allowed value (inclusive).
            Defaults to ``None``.
        max (float | None): Maximum allowed value (inclusive).
            Defaults to ``None``.
        lt (float | None): Upper exclusive bound. Defaults to ``None``.
        gt (float | None): Lower exclusive bound. Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        int | float | str: The converted numeric value or blank string.

    Example:
        >>> validate_number("10.5", n_type="float")
        10.5
    """
    return NumberValidator(
        value,
        n_type=n_type,
        min=min,
        max=max,
        lt=lt,
        gt=gt,
        blank=blank,
        strip=strip,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()


def validate_int(
    value: str,
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    min: float | None = None,
    max: float | None = None,
    lt: float | None = None,
    gt: float | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> int | str:
    """Validate an integer value conveniently.

    Args:
        value (str): The value to validate.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        min (float | None): Minimum allowed value (inclusive).
            Defaults to ``None``.
        max (float | None): Maximum allowed value (inclusive).
            Defaults to ``None``.
        lt (float | None): Upper exclusive bound. Defaults to ``None``.
        gt (float | None): Lower exclusive bound. Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        int | str: The converted integer value or blank string.

    Example:
        >>> validate_int("100", min=1, max=200)
        100
    """
    return validate_number(
        value,
        blank=blank,
        strip=strip,
        n_type="int",
        min=min,
        max=max,
        lt=lt,
        gt=gt,
        exc_msg=exc_msg,
        lang=lang,
    )  # type: ignore[return-value]


def validate_float(
    value: str,
    *,
    blank: bool = False,
    strip: str | bool | None = None,
    min: float | None = None,
    max: float | None = None,
    lt: float | None = None,
    gt: float | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> float | str:
    """Validate a float value conveniently.

    Args:
        value (str): The value to validate.
        blank (bool): If True, a blank string will be accepted. Defaults
            to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        min (float | None): Minimum allowed value (inclusive).
            Defaults to ``None``.
        max (float | None): Maximum allowed value (inclusive).
            Defaults to ``None``.
        lt (float | None): Upper exclusive bound. Defaults to ``None``.
        gt (float | None): Lower exclusive bound. Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        float | str: The converted float value or blank string.

    Example:
        >>> validate_float("3.14159")
        3.14159
    """
    return validate_number(
        value,
        blank=blank,
        strip=strip,
        n_type="float",
        min=min,
        max=max,
        lt=lt,
        gt=gt,
        exc_msg=exc_msg,
        lang=lang,
    )
