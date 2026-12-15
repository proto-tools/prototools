from unittest.mock import patch

from prototools.keyboard.base import Keyboard
from prototools.keyboard.navigation import arrow_movement, move_position
from prototools.keyboard.typing import press, typewrite
from prototools.keyboard.windows import is_shift_character


def test_keyboard_actions() -> None:
    """Test translation of keys to logical keyboard actions."""
    assert Keyboard.action("j") == "DOWN"
    assert Keyboard.action("k") == "UP"
    assert Keyboard.action("h") == "LEFT"
    assert Keyboard.action("l") == "RIGHT"
    assert Keyboard.action("q") == "ESC"
    assert Keyboard.action("UNKNOWN_KEY") == "UNKNOWN"


def test_keyboard_helpers() -> None:
    """Test helper validation methods for special keys."""
    assert Keyboard.is_enter("\n") is True
    assert Keyboard.is_enter("a") is False
    assert Keyboard.is_escape("\x1b") is True
    assert Keyboard.is_escape("a") is False


def test_arrow_position() -> None:
    """Test menu position wrapping logic with the new modulo approach."""
    size = 3
    assert move_position(0, size, "DOWN") == 1
    assert move_position(1, size, "DOWN") == 2
    assert move_position(2, size, "DOWN") == 0
    assert move_position(0, size, "UP") == 2
    assert move_position(2, size, "UP") == 1
    assert move_position(1, size, "ENTER") == 1
    assert move_position(0, 0, "DOWN") == 0


def test_arrow_movement() -> None:
    """Test arrow movement execution calling the provided callback."""
    called_with = []

    def mock_callback(dx: int, dy: int) -> None:
        called_with.append((dx, dy))

    assert arrow_movement("LEFT", mock_callback) is True
    assert called_with[-1] == (-1, 0)
    assert arrow_movement("RIGHT", mock_callback) is True
    assert called_with[-1] == (1, 0)
    assert arrow_movement("UP", mock_callback) is True
    assert called_with[-1] == (0, -1)
    assert arrow_movement("DOWN", mock_callback) is True
    assert called_with[-1] == (0, 1)
    assert arrow_movement("ESC", mock_callback) is False


def test_is_shift_character() -> None:
    """Test detection of characters requiring the shift modifier."""
    assert is_shift_character("A") is True
    assert is_shift_character("a") is False
    assert is_shift_character("!") is True
    assert is_shift_character("5") is False


@patch("prototools.keyboard.typing.key_down")
@patch("prototools.keyboard.typing.key_up")
def test_press(mock_key_up, mock_key_down) -> None:
    """Test high-level press execution function."""
    press("a", presses=2)
    assert mock_key_down.call_count == 2
    assert mock_key_up.call_count == 2


@patch("prototools.keyboard.typing.press")
def test_typewrite(mock_press) -> None:
    """Test message typewrite execution."""
    typewrite("abc")
    assert mock_press.call_count == 3
