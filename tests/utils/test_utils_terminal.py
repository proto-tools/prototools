import sys
from unittest.mock import MagicMock, patch

from prototools.core.constants import TERMINAL_WIDTH
from prototools.utils.terminal import (
    clear_current_line,
    clear_multiple_lines,
    clear_screen,
    cursor_down,
    cursor_line_start,
    cursor_to,
    cursor_to_column,
    cursor_to_home,
    cursor_up,
    erase_from_cursor_to_end,
    erase_lines_downward,
    erase_to_line_end,
    flush_screen,
    hide_cursor,
    move_cursor,
    print_chars,
    printf,
    println,
    restore_cursor,
    show_blinking_cursor,
    show_cursor,
    terminal_size,
    write,
    write_clear_lines,
)


@patch("os.system")
def test_clear_screen_windows(mock_system: MagicMock) -> None:
    with patch("os.name", "nt"):
        clear_screen()
        mock_system.assert_called_once_with("cls")


@patch("os.system")
def test_clear_screen_posix(mock_system: MagicMock) -> None:
    with patch("os.name", "posix"):
        clear_screen()
        mock_system.assert_called_once_with("clear")


@patch.object(sys.stdout, "write")
@patch.object(sys.stdout, "flush")
def test_hide_cursor(mock_flush: MagicMock, mock_write: MagicMock) -> None:
    hide_cursor()
    mock_write.assert_called_once_with("\033[?25l")
    mock_flush.assert_called_once()


@patch.object(sys.stdout, "write")
@patch.object(sys.stdout, "flush")
def test_show_cursor(mock_flush: MagicMock, mock_write: MagicMock) -> None:
    show_cursor()
    mock_write.assert_called_once_with("\033[?25h")
    mock_flush.assert_called_once()


@patch.object(sys.stdout, "write")
@patch.object(sys.stdout, "flush")
def test_restore_cursor(mock_flush: MagicMock, mock_write: MagicMock) -> None:
    restore_cursor()
    mock_write.assert_called_once_with("\033[0 q")
    mock_flush.assert_called_once()


@patch.object(sys.stdout, "write")
@patch.object(sys.stdout, "flush")
def test_show_blinking_cursor(mock_flush: MagicMock, mock_write: MagicMock) -> None:
    show_blinking_cursor()
    mock_write.assert_called_once_with("\033[?25h\033[1 q")
    mock_flush.assert_called_once()


@patch.object(sys.stdout, "write")
def test_write_and_flush(mock_write: MagicMock) -> None:
    with patch.object(sys.stdout, "flush") as mock_flush:
        write("hello")
        mock_write.assert_called_once_with("hello")
        flush_screen()
        mock_flush.assert_called_once()


@patch.object(sys.stdout, "write")
def test_cursor_movements(mock_write: MagicMock) -> None:
    cursor_up(2)
    mock_write.assert_any_call("\033[2A")
    cursor_up(0)  # Should return early
    cursor_down(3)
    mock_write.assert_any_call("\033[3B")
    cursor_down(-1)  # Should return early
    cursor_line_start()
    mock_write.assert_any_call("\r")
    cursor_to_home()
    mock_write.assert_any_call("\033[H")
    cursor_to_column(5)
    mock_write.assert_any_call("\033[5G")
    cursor_to(4, 10)
    mock_write.assert_any_call("\033[4;10H")
    cursor_to(0, 5)  # Should return early due to invalid row/col
    move_cursor(2, 3)
    mock_write.assert_any_call("\033[2;3H")


@patch.object(sys.stdout, "write")
def test_line_clearing_and_erasing(mock_write: MagicMock) -> None:
    clear_current_line()
    mock_write.assert_any_call("\033[2K")
    erase_from_cursor_to_end()
    mock_write.assert_any_call("\033[J")
    erase_lines_downward(2)
    clear_multiple_lines(2)


@patch.object(sys.stdout, "write")
def test_printf_and_println(mock_write: MagicMock) -> None:
    printf("foo", "bar")
    mock_write.assert_called_once_with("foobar")
    mock_write.reset_mock()
    println("hello", " world")
    mock_write.assert_called_once_with("hello world\n")


@patch("os.get_terminal_size")
def test_terminal_size_supported_platform(mock_get_size: MagicMock) -> None:
    mock_get_size.return_value = (80, 24)
    with patch("sys.platform", "linux"):
        size = terminal_size()
        assert size == 80
        mock_get_size.assert_called_once()


def test_terminal_size_fallback_platform() -> None:
    with patch("os.get_terminal_size", side_effect=OSError):
        size = terminal_size()
        assert size == TERMINAL_WIDTH


def test_print_chars_as_string() -> None:
    output = print_chars(chars_per_line=16, max_code_point=0x40, as_string=True)
    assert isinstance(output, str)
    assert "0x00020:" in output


@patch("builtins.print")
def test_print_chars_to_stdout(mock_print: MagicMock) -> None:
    result = print_chars(chars_per_line=16, max_code_point=0x35, as_string=False)
    assert result is None
    assert mock_print.called


@patch.object(sys.stdout, "write")
def test_erase_to_line_end(mock_write: MagicMock) -> None:
    erase_to_line_end()
    mock_write.assert_called_once_with("\033[K")


@patch.object(sys.stdout, "write")
def test_write_clear_lines(mock_write: MagicMock) -> None:
    write_clear_lines(["line1", "line2"])
    assert mock_write.call_args_list == [
        (("line1",),),
        (("\033[K",),),
        (("\n",),),
        (("line2",),),
        (("\033[K",),),
    ]
    mock_write.reset_mock()
    write_clear_lines(["a", "b"], sep=" | ")
    assert mock_write.call_args_list == [
        (("a",),),
        (("\033[K",),),
        ((" | ",),),
        (("b",),),
        (("\033[K",),),
    ]
    mock_write.reset_mock()
    write_clear_lines([])
    mock_write.assert_not_called()
