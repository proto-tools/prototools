from __future__ import annotations

from collections.abc import Callable
from typing import Self, overload


class EmptyMaybeError(Exception):
    """Raised when attempting to unwrap or access an empty ``Maybe``
    instance.
    """


class Maybe[T]:
    """A Monad/Option class representing optional values to avoid explicit
    null-checks.

    Args:
        value (T | None): The wrapped value, defaults to ``None``.
        contains_value (bool): Whether the ``Maybe`` holds a valid value.
            Defaults to ``True``.

    Example:

        >>> f = lambda x: x + 3
        >>> r = Maybe(2) | f | f
        >>> print(r)
        8
    """

    def __init__(self, value: T | None = None, contains_value: bool = True) -> None:
        if value is None:
            self.value: T | None = None
            self.contains_value = False
        else:
            self.value = value
            self.contains_value = contains_value

    @classmethod
    def nothing(cls) -> Self:
        """Create an empty ``Maybe`` instance.

        Returns:
            Maybe[Any]: An empty ``Maybe`` instance representing a missing
            value.
        """
        return cls(None, contains_value=False)

    @classmethod
    def of(cls, value: T | None) -> Maybe[T]:
        """Create a ``Maybe`` instance from a value, automatically handling
        ``None``.

        Args:
            value (T | None): The value to wrap.

        Returns:
            Maybe[T]: A ``Maybe`` instance containing the value or empty
            if ``None``.
        """
        if value is None:
            return cls.nothing()
        return cls(value, contains_value=True)

    def unwrap(self) -> T:
        """Extract the inner value or raise an exception if empty.

        Returns:
            T: The inner value.

        Raises:
            EmptyMaybeError: If the ``Maybe`` does not contain a valid
            value.
        """
        if not self.contains_value or self.value is None:
            raise EmptyMaybeError(
                "Attempted to unwrap an empty or invalid Maybe instance."
            )
        return self.value

    @overload
    def get(self) -> T | None: ...

    @overload
    def get[D](self, default: D) -> T | D: ...

    def get[D](self, default: D | None = None) -> T | D | None:
        """Retrieve the inner value or a default fallback if empty.

        Args:
            default (D | None): Fallback value if the ``Maybe`` is empty.
                Defaults to ``None``.

        Returns:
            T | D | None: The inner value or the fallback default.
        """
        try:
            return self.unwrap()
        except EmptyMaybeError:
            return default

    def bind[U](self, func: Callable[[T], U]) -> Maybe[U]:
        """Apply a function to the wrapped value and return a new ``Maybe``.

        Args:
            func (Callable[[T], U]): A function to apply to the internal
                value.

        Returns:
            Maybe[U]: A new ``Maybe`` instance containing the transformed
            result or an empty ``Maybe``.
        """
        if not self.contains_value or self.value is None:
            return Maybe.nothing()
        try:
            result = func(self.value)
            return Maybe.of(result)
        except Exception:  # noqa: BLE001
            return Maybe.nothing()

    def __or__[U](self, func: Callable[[T], U]) -> Maybe[U]:
        """Pipe operator support for binding functions.

        Args:
            func (Callable[[T], U]): A function to apply via bind.

        Returns:
            Maybe[U]: The resulting transformed ``Maybe`` instance.
        """
        return self.bind(func)

    def __str__(self) -> str:
        try:
            return str(self.unwrap())
        except EmptyMaybeError:
            return "Nothing"

    def __repr__(self) -> str:
        try:
            return f"Maybe({self.unwrap()!r})"
        except EmptyMaybeError:
            return "Maybe.nothing()"
