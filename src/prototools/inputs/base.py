import builtins
import time
from collections.abc import Callable
from typing import Any

from ..validators.base import (
    RetryLimitException,
    TimeoutException,
    ValidationException,
    ValidatorsException,
)


class Input:
    """Base class for interactive input handling.

    Args:
        prompt (str): Prompts the user to enter input.
            Defaults to ``"> "``.
        default (Any, optional): Default value to use on timeout or limit
            failure. Defaults to ``None``.
        timeout (float | int | None, optional): Time in seconds to enter
            an input. Defaults to ``None``.
        limit (int | None, optional): Number of tries to enter a valid
            input. Defaults to ``None``.
        function (Callable[[Any], Any] | None, optional): Optional
            function to transform the user's input. Defaults to ``None``.
        validation (Callable[[Any], Any] | None, optional): Optional
            validator function. Defaults to ``None``.

    Example:
        >>> user_input = Input(prompt="Enter name: ", default="Guest")
        >>> name = user_input.get()
    """

    def __init__(
        self,
        prompt: str = "> ",
        default: Any = None,
        timeout: float | None = None,
        limit: int | None = None,
        function: Callable[[Any], Any] | None = None,
        validation: Callable[[Any], Any] | None = None,
    ) -> None:
        self.prompt = prompt
        self.default = default
        self.timeout = timeout
        self.limit = limit
        self.function = function
        self.validation = validation
        self._validate_parameters()

    def _validate_parameters(self) -> None:
        """Validate input initialization parameters.

        Raises:
            ValidatorsException: If parameter types or bounds are invalid.
        """
        if not isinstance(self.prompt, str):
            raise ValidatorsException("'prompt' must be a str")
        if self.timeout is not None:
            if not isinstance(self.timeout, (int, float)):
                raise ValidatorsException("'timeout' must be an int or float")
            if self.timeout < 0:
                raise ValidatorsException("'timeout' must not be negative")
        if self.limit is not None:
            if not isinstance(self.limit, int):
                raise ValidatorsException("'limit' must be an int")
            if self.limit < 1:
                raise ValidatorsException("'limit' must be greater than 0")
        if self.function is not None and not callable(self.function):
            raise ValidatorsException("'function' must be a function")
        if self.validation is None or not callable(self.validation):
            raise ValidatorsException("'validation' must be a function")

    def _check_limits(self, start: float, tries: int) -> None:
        """Raise when the timeout or retry limit has been exceeded."""
        if self.timeout is not None and time.monotonic() - start >= self.timeout:
            raise TimeoutException()
        if self.limit is not None and tries >= self.limit:
            raise RetryLimitException()

    def _return_default_or_raise(
        self,
        exception: TimeoutException | RetryLimitException | ValidationException,
    ) -> Any:
        """Return the default value or re-raise a limit exception."""
        if self.default is not None:
            return self.default
        raise exception

    def get(self) -> Any:
        """Prompt for, transform, and validate user input interactively.

        Returns:
            Any: The parsed, transformed, or validated user input (or
            default value).

        Raises:
            TimeoutException: If the timeout is reached without valid
                input (and no default is set).
            RetryLimitException: If retry attempts run out without valid
                input (and no default is set).
            ValidationException: If input validation fails on the final
                attempt.
        """
        start = time.monotonic()
        tries = 0
        while True:
            try:
                self._check_limits(start, tries)
            except (TimeoutException, RetryLimitException) as exc:
                return self._return_default_or_raise(exc)
            print(self.prompt, end="", flush=True)
            value = builtins.input()
            tries += 1
            try:
                if self.function is not None:
                    value = self.function(value)
                if self.validation is not None:
                    result = self.validation(value)
                    return value if result is None else result
                return value
            except ValidationException as exc:
                print(exc)
                if self.limit == 1:
                    return self._return_default_or_raise(exc)
