from __future__ import annotations

import sys
from collections.abc import Callable, Iterable, Sequence
from typing import Any

from ..colors.colorize import create_color
from ..keyboard.navigation import NavigationAction, move_position
from .composer import Composer
from .items import BackItem, ExitItem, FunctionItem, Item, ItemResult, SubmenuItem
from .runner import Runner

type ColorSpec = str | Callable[[str], str]
type InsetsSpec = int | Sequence[int]
type ItemSpec = Item | str | tuple[Any, ...] | list[Any]


class Menu:
    """Interactive menu state and orchestration.

    ``Menu`` owns the menu state and controls option navigation,
    while rendering is delegated to
    :class:`~prototools.menu.composer.Composer` and execution flow is
    handled by :class:`~prototools.menu.runner.Runner`.

    Args:
        title (str): Menu title. Defaults to ``"Menu"``.
        subtitle (str | None): Optional menu subtitle. Defaults to
            ``None``.
        prologue (str | None): Optional text displayed before the items.
            Defaults to ``None``.
        epilogue (str | None): Optional text displayed after the items.
            Defaults to ``None``.
        footer (str | None): Optional footer text. Defaults to ``None``.
        margin (InsetsSpec | None): Outer margin for the menu composer.
            Defaults to ``None``.
        padding (InsetsSpec | None): Inner padding for the menu composer.
            Defaults to ``None``.
        border (str | None): Border style type. Defaults to ``None``.
        color (ColorSpec | None): Color styling for the composer. Defaults to
            ``None``.
        border (str | None): Border style type. Defaults to ``None``.
        composer (Composer | None): Composer used to create the visual
            representation. Defaults to ``None``.
        items (Iterable[ItemSpec] | None): Initial menu items. Defaults to
            ``None``.
        color_select (str | None): Foreground color name for selected
            items. Defaults to ``None``.

    Example:
        >>> menu = Menu(title="Accounts")
        >>> menu.add_item(Item("Personal"))
        >>> menu.add_item(Item("Business"))
        >>> menu.run()
    """

    def __init__(
        self,
        *,
        title: str = "Menu",
        subtitle: str | None = None,
        prologue: str | None = None,
        epilogue: str | None = None,
        footer: str | None = None,
        margin: InsetsSpec | None = None,
        padding: InsetsSpec | None = None,
        border: str | None = None,
        color: ColorSpec | None = None,
        composer: Composer | None = None,
        items: Iterable[ItemSpec] | None = None,
        color_select: str | None = None,
    ) -> None:
        self.title = title
        self.subtitle = subtitle
        self.prologue = prologue
        self.epilogue = epilogue
        self.footer = footer
        self.color_select = color_select
        self.composer = composer or Composer()
        self._items: list[Item] = []
        self._current_index = 0
        self._selected_index: int | None = None
        self._returned_value: Any = None
        self._running = False
        self._parent: Menu | None = None
        self._color_select = (
            create_color(fg=color_select) if color_select is not None else None
        )
        if margin is not None:
            self.composer.layout.set_margin(margin)
        if padding is not None:
            self.composer.layout.set_padding(padding)
        if border is not None:
            self.composer.style.set_border(border)
        if color is not None:
            self.composer.style.set_color(color)
        if items is not None:
            self.add_items(items)

    @property
    def items(self) -> Sequence[Item]:
        """Items currently belonging to the menu."""
        return self._items

    @property
    def is_empty(self) -> bool:
        """Whether the menu has no items."""
        return not self._items

    @property
    def current_index(self) -> int:
        """Index of the currently highlighted item."""
        return self._current_index

    @property
    def current_item(self) -> Item | None:
        """Return the currently highlighted item."""
        if not self._items:
            return None
        return self._items[self._current_index]

    @property
    def selected_index(self) -> int | None:
        """Index of the most recently selected item."""
        return self._selected_index

    @property
    def selected_item(self) -> Item | None:
        """Return the most recently selected item."""
        if self._selected_index is None or not self._items:
            return None
        if not 0 <= self._selected_index < len(self._items):
            return None
        return self._items[self._selected_index]

    @property
    def returned_value(self) -> Any:
        """Value returned by the most recently executed item."""
        return self._returned_value

    @property
    def parent(self) -> Menu | None:
        """Parent menu, if this menu is a submenu."""
        return self._parent

    @property
    def has_parent(self) -> bool:
        """Whether this menu has a parent menu."""
        return self._parent is not None

    def set_parent(self, parent: Menu | None) -> None:
        """Set the parent menu.

        Args:
            parent (Menu | None): The parent menu instance.
        """
        self._parent = parent
        self._normalize_navigation_items()

    @staticmethod
    def _coerce_item(item: ItemSpec) -> Item:
        """Convert a supported shorthand value into an ``Item``.

        Supported values are:

        - ``Item``: returned unchanged.
        - ``str``: converted to ``Item``.
        - ``tuple`` / ``list``: converted to ``FunctionItem``.

        Function shorthand accepts:

        ``(text, function)``
        ``(text, function, args)``
        ``(text, function, args, kwargs)``

        The same forms are accepted as lists.

        Args:
            item: Item or shorthand representation.

        Returns:
            Item: Normalized menu item.

        Raises:
            TypeError: If the value cannot be converted to an ``Item``.
            ValueError: If a tuple/list has an invalid number of values.
        """
        if isinstance(item, Item):
            return item
        if isinstance(item, str):
            return Item(item)
        if isinstance(item, (tuple, list)):
            size = len(item)
            if not 2 <= size <= 4:
                raise ValueError(
                    "function item must contain between 2 and 4 values: "
                    "(text, function[, args[, kwargs]])"
                )
            text, function = item[:2]
            args = item[2] if size >= 3 else ()
            kwargs = item[3] if size == 4 else None
            return FunctionItem(text, function, args=args, kwargs=kwargs)
        raise TypeError("menu item must be an Item, string, tuple, or list")

    def add_item(self, item: ItemSpec) -> None:
        """Add an item to the menu.

        Strings and function shorthands are automatically converted
        into their corresponding ``Item`` instances.

        Supported forms:

        - ``Item``: Added unchanged.
        - ``str``: Converted to ``Item``.
        - ``(text, function)`` or ``[text, function]``: Converted to
            ``FunctionItem``.
        - ``(text, function, args)`` or ``[text, function, args]``:
            Converted to ``FunctionItem`` with positional arguments.
        - ``(text, function, args, kwargs)`` or equivalent list:
            Converted to ``FunctionItem`` with positional and keyword arguments.

        Args:
            item (MenuItem): Item or shorthand representation to add.
        """
        self._items.append(self._coerce_item(item))

    def add_items(self, items: Iterable[ItemSpec]) -> None:
        """Add multiple items to the menu.

        Each item is normalized using :meth:`add_item`.

        Args:
            items (Iterable[MenuItem]): A collection of items or
                shorthand items to add.

        Example:

            >>> add_items(["Accounts", "Settings"])
            >>> add_items([("Accounts", show_accounts), ("Settings", settings)])
            >>> add_items((("Accounts", show_accounts), ("Settings", settings)))
        """
        for item in items:
            self.add_item(item)

    def add_submenu(self, text: str, submenu: Menu | Callable[[], Menu]) -> SubmenuItem:
        """Add a submenu item.

        Args:
            text (str): Text displayed for the submenu.
            submenu (Menu | Callable[[], Menu]): Menu instance or callable
                returning a menu.

        Returns:
            SubmenuItem: The created submenu item.
        """
        item = SubmenuItem(text, submenu)
        self.add_item(item)
        return item

    def _normalize_navigation_items(self) -> None:
        """Ensure the appropriate navigation item is present and last."""
        navigation_type = BackItem if self.has_parent else ExitItem
        navigation_item = next(
            (item for item in self._items if isinstance(item, navigation_type)),
            None,
        )
        self._items = [
            item for item in self._items if not isinstance(item, (BackItem, ExitItem))
        ]
        self._items.append(
            navigation_item if navigation_item is not None else navigation_type()
        )
        if self._current_index >= len(self._items):
            self._current_index = max(0, len(self._items) - 1)

    def reset(self) -> None:
        """Reset menu interaction state."""
        self._current_index = 0
        self._selected_index = None
        self._returned_value = None

    def move(self, action: NavigationAction) -> int:
        """Move the current selection.

        Selection wraps around at the beginning and end of the list.

        Args:
            action (NavigationAction): Navigation action.

        Returns:
            int: The new current index.
        """
        if self.is_empty:
            self._current_index = 0
            return self._current_index
        self._current_index = move_position(
            self._current_index,
            len(self._items),
            action,
        )
        return self._current_index

    def next(self) -> int:
        """Move to the next item.

        Returns:
            int: The new current index.
        """
        return self.move(NavigationAction.NEXT)

    def previous(self) -> int:
        """Move to the previous item.

        Returns:
            int: The new current index.
        """
        return self.move(NavigationAction.PREVIOUS)

    def select(self, index: int | None = None) -> ItemResult:
        """Select and execute an item.

        If ``index`` is omitted, execute the currently highlighted item.
        Otherwise, move the current position to ``index`` and execute it.

        Args:
            index (int | None): Zero-based item index. Defaults to
                ``None``.

        Returns:
            ItemResult: Result produced by the selected item.

        Raises:
            IndexError: If ``index`` is outside the item list.
            RuntimeError: If the menu has no items or the selection is invalid.
        """
        if self.is_empty:
            raise RuntimeError("Cannot select from an empty menu.")
        if index is not None:
            if not 0 <= index < len(self._items):
                raise IndexError(f"Menu item index out of range: {index}.")
            self._current_index = index
        item = self.current_item
        if item is None:
            raise RuntimeError("Menu selection is invalid.")
        self._selected_index = self._current_index
        result = item.execute()
        if result.value is not None:
            self._returned_value = result.value
        return result

    @property
    def is_running(self) -> bool:
        """Whether the menu interaction loop is running."""
        return self._running

    def start(self) -> None:
        """Mark the menu as running."""
        self._normalize_navigation_items()
        self._running = True

    def stop(self) -> None:
        """Stop the menu."""
        self._running = False

    def render(self) -> str:
        """Render the menu as string.

        Returns:
            str: The fully composed menu string representation.
        """
        return "\n".join(
            self.composer.compose(
                title=self.title,
                subtitle=self.subtitle,
                prologue=self.prologue,
                items=self._items,
                current_index=self._current_index,
                epilogue=self.epilogue,
                footer=self.footer,
                color_select=self._color_select,
            )
        )

    def draw(self) -> None:
        """Render the menu to ``stdout``."""
        sys.stdout.write(self.render())
        sys.stdout.flush()

    def run(self) -> Any:
        """Run the menu interactively.

        Returns:
            Any: The final returned value from the runner session.
        """
        return Runner(self).run()
