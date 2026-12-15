from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .menu import Menu


@dataclass(frozen=True, slots=True)
class ItemResult:
    """Result produced by a menu item.

    If both ``should_exit`` and ``should_back`` are set, ``should_exit``
    takes precedence in :class:`~prototools.menu.runner.Runner`.

    Args:
        value (Any): Value produced by the item's action.
            Defaults to ``None``.
        should_exit (bool): Whether the current menu should stop after
            execution. Defaults to ``False``.
        should_back (bool): Whether the current menu should return to
            its parent. Defaults to ``False``.
        submenu (Menu | None): Submenu instance to open. Defaults to
            ``None``.
    """

    value: Any = None
    should_exit: bool = False
    should_back: bool = False
    submenu: Menu | None = None


class Item:
    """Base class for a selectable menu item.

    Items contain menu-option behavior only. Rendering, keyboard input,
    terminal state, and menu lifecycle are handled elsewhere.

    Args:
        text (str): Text displayed for the item.

    Raises:
        TypeError: If ``text`` is not a string.

    Note:
        Subclasses can override :meth:`execute` to provide behavior.

    Example:
        >>> item = Item("Accounts")
        >>> item.text
        'Accounts'
    """

    def __init__(self, text: str) -> None:
        if not isinstance(text, str):
            raise TypeError("item text must be a string")
        self.text = text

    def execute(self) -> ItemResult:
        """Execute the item.

        The base item has no action and therefore produces an empty
        result.

        Returns:
            ItemResult: Result of the execution.
        """
        return ItemResult()

    def __str__(self) -> str:
        return self.text


class FunctionItem(Item):
    """Menu item that executes a callable.

    Args:
        text (str): Text displayed for the item.
        function (Callable[..., Any]): Callable executed when the item
            is selected.
        args (tuple[Any, ...]): Positional arguments passed to the callable.
            Defaults to ``()``.
        kwargs (dict[str, Any] | None): Keyword arguments passed to the
            callable. Defaults to ``None``.

    Raises:
        TypeError: If ``function`` is not callable, ``args`` is not a
            tuple, or ``kwargs`` is not a dictionary.
    """

    def __init__(
        self,
        text: str,
        function: Callable[..., Any],
        *,
        args: tuple[Any, ...] = (),
        kwargs: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(text=text)
        if not callable(function):
            raise TypeError("function must be callable")
        if not isinstance(args, tuple):
            raise TypeError("args must be a tuple")
        if kwargs is not None and not isinstance(kwargs, dict):
            raise TypeError("kwargs must be a dictionary")
        self.function = function
        self.args = args
        self.kwargs = {} if kwargs is None else kwargs.copy()

    def execute(self) -> ItemResult:
        """Execute the configured function and return its result.

        Returns:
            ItemResult: Result containing the function's return value.
        """
        return ItemResult(value=self.function(*self.args, **self.kwargs))


class ExitItem(Item):
    """Menu item that requests the current menu to exit.

    Args:
        text (str): Text displayed for the item. Defaults to ``"Exit"``.
    """

    def __init__(self, text: str = "Exit") -> None:
        super().__init__(text=text)

    def execute(self) -> ItemResult:
        """Return an exit result.

        Returns:
            ItemResult: Result with ``should_exit`` set to ``True``.
        """
        return ItemResult(should_exit=True)


class BackItem(Item):
    """Menu item that requests the current menu to go back.

    Args:
        text (str): Text displayed for the item. Defaults to ``"Back"``.
    """

    def __init__(self, text: str = "Back") -> None:
        super().__init__(text=text)

    def execute(self) -> ItemResult:
        """Return a back result.

        Returns:
            ItemResult: Result with ``should_back`` set to ``True``.
        """
        return ItemResult(should_back=True)


class SubmenuItem(Item):
    """Menu item that opens another menu as a submenu.

    The submenu can either be an already-created menu instance or a
    callable that creates/resolves one when the item is executed.

    Args:
        text (str): Text displayed for the item.
        submenu (Menu | Callable[[], Menu]): ``Menu`` instance or
            callable returning a menu.

    Raises:
        TypeError: If ``submenu`` is neither a valid Menu-like object
        nor a callable.
    """

    def __init__(self, text: str, submenu: Menu | Callable[[], Menu]) -> None:
        super().__init__(text=text)
        if not callable(submenu) and not hasattr(submenu, "run"):
            raise TypeError("submenu must be a 'Menu' or a callable returning a 'Menu'")
        self._submenu = submenu

    @property
    def submenu(self) -> Menu:
        """Resolve and return the submenu instance.

        Returns:
            Menu: Resolved submenu instance.

        Raises:
            TypeError: If the resolved object does not behave like a menu.
        """
        submenu = self._submenu() if callable(self._submenu) else self._submenu
        if not hasattr(submenu, "run"):
            raise TypeError("submenu factory must return a 'Menu'")
        return submenu

    def execute(self) -> ItemResult:
        """Return a result requesting the submenu to be opened.

        The submenu is not executed directly here; its lifecycle is handled
        by :class:`~prototools.menu.runner.Runner`.

        Returns:
            ItemResult: Result containing the resolved submenu.
        """
        return ItemResult(submenu=self.submenu)
