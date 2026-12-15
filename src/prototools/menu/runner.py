from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from ..keyboard.base import KeyAction, Keyboard
from ..utils.terminal import (
    clear_current_line,
    clear_screen,
    cursor_line_start,
    cursor_up,
    flush_screen,
    hide_cursor,
    restore_cursor,
    show_blinking_cursor,
    show_cursor,
    write,
)

if TYPE_CHECKING:
    from .menu import Menu


class Runner:
    """Manage interactive execution of a ``Menu``.

    ``Runner`` owns the terminal interaction loop. It translates
    keyboard actions into menu operations and controls the pause between
    item execution and the next menu render.

    Args:
        menu (Menu): The menu instance to run interactively.
        read_action (Callable[[], KeyAction] | None): Custom action reader
            for testing or custom input sources. Defaults to
            :meth:`Keyboard.read_action`.
    """

    def __init__(
        self,
        menu: Menu,
        *,
        read_action: Callable[[], KeyAction] | None = None,
        input_fn: Callable[[str], str] | None = None,
    ) -> None:
        self.menu = menu
        self._read_action = read_action or Keyboard.read_action
        self._menu_stack: list[Menu] = []
        self._rendered_lines = 0

    @property
    def current_menu(self) -> Menu:
        """Return the currently active menu."""
        if not self._menu_stack:
            raise RuntimeError("Menu runner has not been started.")
        return self._menu_stack[-1]

    @property
    def is_root(self) -> bool:
        """Whether the current menu is the root menu."""
        return len(self._menu_stack) == 1

    def _wait_for_continue(self) -> None:
        """Pause after an item has been executed, waiting for user input."""
        show_blinking_cursor()
        write("\nPress ENTER to continue...")
        flush_screen()
        try:
            while self._read_action() != KeyAction.ENTER:
                pass
        finally:
            hide_cursor()

    def _open_submenu(self, submenu: Menu) -> None:
        """Open a submenu and push it onto the active menu stack.

        Args:
            submenu (Menu): The submenu instance to open.
        """
        submenu.set_parent(self.current_menu)
        submenu.reset()
        submenu.start()
        self._menu_stack.append(submenu)

    def _go_back(self) -> None:
        """Return to the parent menu or exit the root menu if already at
        the top level.
        """
        if self.is_root:
            self.current_menu.stop()
            return
        current = self._menu_stack.pop()
        current.stop()
        self.current_menu.start()

    def _exit(self) -> None:
        """Exit the complete menu session by stopping all active menus
        in the stack.
        """
        for menu in reversed(self._menu_stack):
            menu.stop()
        self._menu_stack.clear()
        self.menu.stop()

    def _render_menu(self) -> None:
        """Render the active menu in place without clearing the screen."""
        output = self.current_menu.render()
        new_lines = output.splitlines()
        if self._rendered_lines > 1:
            cursor_up(self._rendered_lines - 1)
        cursor_line_start()
        total_lines = max(self._rendered_lines, len(new_lines))
        for index in range(total_lines):
            clear_current_line()
            if index < len(new_lines):
                write(new_lines[index])
            if index < total_lines - 1:
                write("\n")
        if total_lines > 1:
            cursor_up(total_lines - 1)
        cursor_line_start()
        flush_screen()
        self._rendered_lines = len(new_lines)

    def _handle_selection(self) -> None:
        """Execute the current item and handle its result (submenus,
        values, exit, or back actions).
        """
        show_blinking_cursor()
        try:
            result = self.current_menu.select()
        finally:
            hide_cursor()
        if result.value is not None:
            self.menu._returned_value = result.value
            print(f"\n{result.value}")
        if result.submenu is not None:
            self._open_submenu(result.submenu)
            return
        if result.should_exit:
            self._exit()
            return
        if result.should_back:
            self._go_back()
            return
        self._wait_for_continue()

    def _handle_action(self, action: KeyAction) -> None:
        """Handle one logical keyboard action.

        Args:
            action (KeyAction): The keyboard action to process.
        """
        match action:
            case KeyAction.UP:
                self.current_menu.previous()
            case KeyAction.DOWN:
                self.current_menu.next()
            case KeyAction.ENTER:
                clear_screen()
                self._handle_selection()
            case KeyAction.ESC:
                self._go_back()

    def _refresh_screen(self) -> None:
        """Helper to clear the terminal and force a full menu re-render."""
        clear_screen()
        self._rendered_lines = 0
        self._render_menu()

    def run(self) -> Any:
        """Run the menu interactively.

        Keyboard input is translated to logical actions by
        :class:`~prototools.keyboard.base.Keyboard`.

        Keyboard navigation uses:

        - ``UP`` / ``DOWN`` to move.
        - ``ENTER`` to select.
        - ``ESC`` to go back or stop the menu.

        Returns:
            Any: The value returned by the most recently executed item,
            or ``None``.
        """
        self.menu.reset()
        self.menu.start()
        self._menu_stack = [self.menu]
        self._rendered_lines = 0
        try:
            hide_cursor()
            clear_screen()
            self._render_menu()
            while self._menu_stack and self.menu.is_running:
                action = self._read_action()
                self._handle_action(action)
                if not self._menu_stack or not self.menu.is_running:
                    break
                if action in (KeyAction.UP, KeyAction.DOWN):
                    self._render_menu()
                else:
                    self._refresh_screen()
        except KeyboardInterrupt:
            self._exit()
        finally:
            show_cursor()
            restore_cursor()
            clear_screen()
        return self.menu.returned_value
