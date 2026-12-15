from __future__ import annotations

import time
from collections.abc import Callable
from getpass import getpass
from typing import Any

from ..validators.base import RetryLimitException, TimeoutException, ValidationException
from .base import Input


class PasswordInput(Input):
    """Interactive input handler for secure password collection without
    echoing.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"Password: "``.
        default (Any, optional): Default value to return on timeout or
            retry limit. Defaults to ``None``.
        timeout (float | None): Time in seconds to enter input.
            Defaults to ``None``.
        limit (int | None): Number of tries to enter a valid input.
            Defaults to ``None``.
        function (Callable[[Any], Any] | None): Optional input
            transformation function. Defaults to ``None``.
        validation (Callable[[Any], Any] | None): Optional validator
            function. Defaults to ``None``.

    Example:
        >>> pwd_input = PasswordInput(prompt="Enter secure password: ", limit=3)
        >>> password = pwd_input.get()
    """

    def __init__(
        self,
        prompt: str = "Password: ",
        default: Any = None,
        timeout: float | None = None,
        limit: int | None = None,
        function: Callable[[Any], Any] | None = None,
        validation: Callable[[Any], Any] | None = None,
    ) -> None:
        super().__init__(
            prompt=prompt,
            default=default,
            timeout=timeout,
            limit=limit,
            function=function,
            validation=validation,
        )

    def get(self) -> str | Any:
        """Prompt securely for password input, applying transformations
        and validation.

        Returns:
            str | Any: The validated password string or default value.

        Raises:
            TimeoutException: If the timeout is reached without input.
            RetryLimitException: If retry attempts run out.
            ValidationException: If validation fails on the final attempt.
        """
        start = time.monotonic()
        tries = 0
        while True:
            try:
                self._check_limits(start, tries)
            except (TimeoutException, RetryLimitException) as exc:
                return self._return_default_or_raise(exc)
            try:
                value = getpass(prompt=self.prompt)
            except (KeyboardInterrupt, EOFError) as exc:
                if self.default is not None:
                    return self.default
                raise RetryLimitException() from exc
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
                if self.limit is not None and tries >= self.limit:
                    if self.default is not None:
                        return self.default
                    raise RetryLimitException() from exc


def password_input(
    prompt: str = "Password: ",
    default: Any = None,
    timeout: float | None = None,
    limit: int | None = None,
    function: Callable[[Any], Any] | None = None,
    validation: Callable[[Any], Any] | None = None,
) -> str | Any:
    """Prompt the user to enter a password securely without echoing it.

    Args:
        prompt (str): The prompt string displayed to the user.
            Defaults to ``"Password: "``.
        default (Any, optional): Default value to return on timeout or
            retry limit. Defaults to ``None``.
        timeout (float | None): Time in seconds to enter input.
            Defaults to ``None``.
        limit (int | None): Number of tries to enter a valid input.
            Defaults to ``None``.
        function (Callable[[Any], Any] | None): Optional input
            transformation function. Defaults to ``None``.
        validation (Callable[[Any], Any] | None): Optional validator
            function. Defaults to ``None``.

    Returns:
        str | Any: The validated password string or default value.

    Example:
        >>> password = password_input(prompt="Secret key: ")
    """
    return PasswordInput(
        prompt=prompt,
        default=default,
        timeout=timeout,
        limit=limit,
        function=function,
        validation=validation if validation is not None else lambda _: None,
    ).get()
