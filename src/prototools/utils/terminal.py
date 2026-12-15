import os
import sys
from collections.abc import Iterable
from typing import Any

from ..core.constants import TERMINAL_WIDTH


def write(text: str) -> None:
    """Write text directly to the standard output."""
    sys.stdout.write(text)


def clear_screen() -> None:
    """Clear the screen."""
    os.system("cls" if os.name == "nt" else "clear")


def flush_screen() -> None:
    """Flush any buffered standard output to screen."""
    sys.stdout.flush()


def hide_cursor() -> None:
    """Hide console cursor."""
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def show_cursor() -> None:
    """Show console cursor."""
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def restore_cursor() -> None:
    """Restore console cursor default style."""
    sys.stdout.write("\033[0 q")
    sys.stdout.flush()


def show_blinking_cursor() -> None:
    """Show console cursor as a blinking block."""
    sys.stdout.write("\033[?25h\033[1 q")
    sys.stdout.flush()


def cursor_up(lines: int = 1) -> None:
    """Move the cursor up by a specified number of lines."""
    if lines <= 0:
        return
    sys.stdout.write(f"\033[{lines}A")


def cursor_down(lines: int = 1) -> None:
    """Move the cursor down by a specified number of lines."""
    if lines <= 0:
        return
    sys.stdout.write(f"\033[{lines}B")


def cursor_line_start() -> None:
    """Move the cursor to the beginning of the current line."""
    sys.stdout.write("\r")


def cursor_to_home() -> None:
    """Move the cursor to the top-left corner (home position 1,1) of the screen."""
    sys.stdout.write("\033[H")


def cursor_to_column(column: int = 1) -> None:
    """Move the cursor to a specific column on the current line."""
    sys.stdout.write(f"\033[{column}G")


def cursor_to(row: int, col: int = 1) -> None:
    """Move the cursor to a specific row and column on the screen."""
    if row <= 0 or col <= 0:
        return
    sys.stdout.write(f"\033[{row};{col}H")


def clear_current_line() -> None:
    sys.stdout.write("\033[2K")


def erase_lines_downward(count: int) -> None:
    """Erase a specified number of lines downward from the current position and return."""
    for _ in range(max(0, count)):
        clear_current_line()
        sys.stdout.write("\033[1B")
    if count > 0:
        sys.stdout.write(f"\033[{count}A")


def erase_to_line_end() -> None:
    """Erase from the current cursor position to the end of the line."""
    sys.stdout.write("\033[K")


def write_clear_lines(lines: Iterable[str], *, sep: str = "\n") -> None:
    """Write ``lines`` while clearing any trailing characters on each line."""
    for index, line in enumerate(lines):
        if index > 0:
            sys.stdout.write(sep)
        sys.stdout.write(line)
        erase_to_line_end()


def clear_multiple_lines(count: int) -> None:
    """Clear a specified number of consecutive lines using line breaks."""
    for i in range(count):
        clear_current_line()
        if i < count - 1:
            sys.stdout.write("\n")


def erase_from_cursor_to_end() -> None:
    """Erase the screen from the current cursor position to the end of the screen."""
    sys.stdout.write("\033[J")


def move_cursor(row: int, col: int = 1) -> None:
    sys.stdout.write(f"\033[{row};{col}H")


def printf(*args: Any) -> None:
    """Print the arguments to the screen.

    Args:
        *args (Any): Variable length argument list.
    """
    sys.stdout.write("".join(str(arg) for arg in args))


def println(*args: Any) -> None:
    """Print the arguments to the screen, including an appended
    newline character.

    Args:
        *args (Any): Variable length argument list.
    """
    sys.stdout.write("".join(str(arg) for arg in args) + "\n")


def terminal_size() -> int:
    """Returns the width of the terminal.

    Returns:
        int: Terminal's width.
    """
    try:
        return os.get_terminal_size()[0]
    except (AttributeError, OSError):
        return TERMINAL_WIDTH


def print_chars(
    chars_per_line: int = 32, max_code_point: int = 0x20000, as_string: bool = False
) -> str | None:
    """Print or return a formatted table of Unicode characters to help
    explore symbols, icons, and special glyphs supported by the terminal.

    Args:
        chars_per_line (int): Number of characters displayed per line.
        max_code_point (int): The last Unicode code point to display
            (up to ``0x10FFFF``).
        as_string (bool): If ``True``, returns the output as a string
            instead of printing.

    Returns:
        str | None: The generated character grid as a string if as_string
            is ``True``, else ``None``.
    """
    max_code_point = min(0x10FFFF, max(0x20, max_code_point))
    lines: list[str] = []
    for row_start in range(0x20, max_code_point + chars_per_line, chars_per_line):
        row_parts = [f"0x{row_start:05x}:"]
        for col_offset in range(chars_per_line):
            if col_offset & 0xF == 0:
                row_parts.append(" ")
            current_code = row_start + col_offset
            try:
                char = chr(current_code)
                row_parts.append(f"{char} ")
            except UnicodeEncodeError:
                row_parts.append("? ")
        line_str = "".join(row_parts)
        if as_string:
            lines.append(line_str + "\n")
        else:
            print(line_str)
    if as_string:
        return "".join(lines)
    return None
