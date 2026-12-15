import os
from collections.abc import Callable, Sequence
from enum import StrEnum, auto
from typing import Any, Final

from ..utils.format import text_width
from .base import KeyAction, Keyboard

MOVEMENT: Final[dict[KeyAction | str, tuple[int, int]]] = {
    KeyAction.LEFT: (-1, 0),
    KeyAction.RIGHT: (1, 0),
    KeyAction.UP: (0, -1),
    KeyAction.DOWN: (0, 1),
}


class NavigationAction(StrEnum):
    """Navigation actions understood by interactive menus."""

    PREVIOUS = auto()
    NEXT = auto()


def move_position(
    position: int, size: int, action: NavigationAction | KeyAction | str
) -> int:
    """Return the next position after a navigation action.

    Navigation wraps around when reaching either end.

    Args:
        position (int): Current zero-based position.
        size (int): Number of available items.
        action (NavigationAction | KeyAction | str): Navigation action
            or key event (``KeyAction.UP``, ``"DOWN"``, etc.).

    Returns:
        int: The new zero-based position.

    Raises:
        ValueError: If ``position`` is outside the valide range.
    """
    if size <= 0:
        return 0
    if not 0 <= position < size:
        raise ValueError("position must be within the item range")
    if isinstance(action, str):
        normalized = action.upper()
        if normalized in (KeyAction.DOWN, NavigationAction.NEXT.upper()):
            return (position + 1) % size
        if normalized in (KeyAction.UP, NavigationAction.PREVIOUS.upper()):
            return (position - 1) % size
        return position
    match action:
        case NavigationAction.NEXT | KeyAction.DOWN:
            return (position + 1) % size
        case NavigationAction.PREVIOUS | KeyAction.UP:
            return (position - 1) % size
        case _:
            return position


def arrow_movement(event: KeyAction | str, function: Callable[..., None]) -> bool:
    """Move an object according to a keyboard action.

    Args:
        event (KeyAction | str): Keyboard action.
        function (Callable[..., None]): Function called with movement
            coordinates.

    Returns:
        bool: ``False`` when movement should stop, otherwise ``True``.
    """
    if event == KeyAction.ESC:
        return False
    direction = MOVEMENT.get(event)
    if direction is not None:
        function(*direction)
    return True


def move_arrow(
    function: Callable[..., None],
    pressed: KeyAction | str = KeyAction.ESC,
    clear: bool = False,
) -> None:
    """Continuously listen for keyboard input to move an object.

    Args:
        function (Callable[..., None]): Function executed on every valid
            movement event.
        pressed (KeyAction | str): Action that stops the loop. Defaults
            to ``KeyAction.ESC``.
        clear (bool): Whether to clear the terminal before starting.
            Defaults to ``False``.

    Returns:
        None
    """
    if clear:
        os.system("cls" if os.name == "nt" else "clear")
    while True:
        event = Keyboard.read_action()
        if event == pressed:
            break
        if not arrow_movement(event, function):
            break


def get_option(options: Sequence[Any], width: int, pad: int) -> int:
    """Get the selected option using keyboard navigation.

    Args:
        options (Sequence[Any]): Available options.
        width (int): Available terminal width.
        pad (int): Additional horizontal padding.

    Returns:
        int: Index of the selected option.
    """
    if not options:
        return 0
    position = 0
    while True:
        option = str(options[position])
        option_width = text_width(option)
        spaces = max(0, width - option_width - pad - 1)
        print(f" {option} {' ' * spaces}", end="\r")
        event = Keyboard.read_action()
        if event in (KeyAction.ENTER, KeyAction.ESC):
            return position
        position = move_position(position, len(options), event)
