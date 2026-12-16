import sys
from unittest.mock import MagicMock, patch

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


def test_keyboard_flush_clears_pending_and_handles_non_tty() -> None:
    """Test flush clears buffered pending keys without failing on non-TTY stdin."""
    Keyboard._pending.appendleft("x")
    Keyboard._pending.appendleft("\x1b[A")

    mock_stdin = MagicMock()
    mock_stdin.fileno.return_value = 0

    with (
        patch.object(Keyboard, "IS_WINDOWS", False),
        patch.object(sys, "stdin", mock_stdin),
        patch("os.isatty", return_value=False),
        patch("termios.tcflush") as mock_tcflush,
    ):
        Keyboard.flush()

    assert len(Keyboard._pending) == 0
    mock_tcflush.assert_not_called()


def test_keyboard_ignore_input_non_tty_and_flushes_on_exit() -> None:
    """Test ignore_input yields cleanly when stdin is not a TTY and flushes on exit."""
    Keyboard._pending.appendleft("stale")
    mock_stdin = MagicMock()
    mock_stdin.fileno.return_value = 0
    entered = False

    with (
        patch.object(Keyboard, "IS_WINDOWS", False),
        patch.object(sys, "stdin", mock_stdin),
        patch("os.isatty", return_value=False),
        patch("termios.tcgetattr") as mock_getattr,
        patch("termios.tcsetattr") as mock_setattr,Keyboard.ignore_input()
    ):
        entered = True
        Keyboard._pending.appendleft("queued_during_block")

    assert entered is True
    assert len(Keyboard._pending) == 0
    mock_getattr.assert_not_called()
    mock_setattr.assert_not_called()


def test_keyboard_ignore_input_tty_suppresses_echo_and_restores() -> None:
    """Test ignore_input clears ECHO on TTY and restores original termios settings."""
    echo_flag = 0x0008
    original_lflag = 0x000F
    settings = [0, 0, 0, original_lflag, 9600, 9600, []]

    mock_stdin = MagicMock()
    mock_stdin.fileno.return_value = 3

    with (
        patch.object(Keyboard, "IS_WINDOWS", False),
        patch.object(sys, "stdin", mock_stdin),
        patch("os.isatty", return_value=True),
        patch("termios.ECHO", echo_flag),
        patch("termios.TCSADRAIN", 1),
        patch("termios.TCIFLUSH", 0),
        patch("termios.tcgetattr", return_value=list(settings)),
        patch("termios.tcsetattr") as mock_setattr,
        patch("termios.tcflush") as mock_tcflush,
    ):
        with Keyboard.ignore_input():
            applied_settings = mock_setattr.call_args_list[0][0][2]
            assert applied_settings[3] == (original_lflag & ~echo_flag)

        restored_settings = mock_setattr.call_args_list[1][0][2]
        assert restored_settings[3] == original_lflag
        mock_tcflush.assert_called_once_with(3, 0)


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
    called_with: list[tuple[int, int]] = []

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
def test_press(mock_key_up: MagicMock, mock_key_down: MagicMock) -> None:
    """Test high-level press execution function."""
    press("a", presses=2)
    assert mock_key_down.call_count == 2
    assert mock_key_up.call_count == 2


@patch("prototools.keyboard.typing.press")
def test_typewrite(mock_press: MagicMock) -> None:
    """Test message typewrite execution."""
    typewrite("abc")
    assert mock_press.call_count == 3
