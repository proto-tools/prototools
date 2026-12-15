import inspect
from collections.abc import Callable, Mapping
from functools import wraps
from typing import Any

ValidatorFunction = Callable[..., Any]
ValidatorSpec = tuple[ValidatorFunction, Mapping[str, Any]]
Validator = ValidatorFunction | ValidatorSpec


def _apply_validator(validator: Validator, value: Any) -> Any:
    """Apply a validator to a value.

    Args:
        validator (Validator): A validator function or a tuple of
            ``(function, options)``.
        value (Any): The value to validate.

    Returns:
        Any: The validated/transformed value.
    """
    if isinstance(validator, tuple):
        function, options = validator
        return function(value, **options)
    return validator(value)


def validate[**P, R](
    **validators: Validator,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Validate selected function arguments before execution.

    Args:
        **validators: Mapping between function parameter names and validators.

    Returns:
        Callable[[Callable[P, R]], Callable[P, R]]: The decorated function
        wrapper.

    Example::

        @validate(age=validate_int)
        def create_user(age):
            return age


        # A validator may also be configured with keyword arguments:
        @validate(age=(validate_int, {"min": 18, "max": 120}))
        def create_user(age):
            return age
    """

    def decorator(function: Callable[P, R]) -> Callable[P, R]:
        signature = inspect.signature(function)

        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = signature.bind(*args, **kwargs)
            for name, validator in validators.items():
                if name not in bound.arguments:
                    continue
                bound.arguments[name] = _apply_validator(
                    validator,
                    bound.arguments[name],
                )
            return function(*bound.args, **bound.kwargs)

        return wrapper

    return decorator
