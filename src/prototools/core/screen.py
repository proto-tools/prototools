from __future__ import annotations

import os
import sys
from collections.abc import Iterable
from typing import Any

from .constants import HEIGHT, WIDTH


class Screen:
    """Representation of a console screen.

    Args:
        width (int): Screen width in columns. Defaults to ``WIDTH``.
        height (int): Screen height in rows. Defaults to ``HEIGHT``.

    Example:
        Script::

            from prototools.core.screen import Screen

            screen = Screen(width=40, height=12)
            screen.println("Ready")
            screen.flush()
    """

    def __init__(self, width: int = WIDTH, height: int = HEIGHT) -> None:
        self.width = width
        self.height = height

    @staticmethod
    def clear() -> None:
        """Clear the screen."""
        os.system("cls" if os.name == "nt" else "clear")

    @staticmethod
    def flush() -> None:
        """Flush any buffered standard output to screen."""
        sys.stdout.flush()

    def input(self, prompt: str = "") -> str:
        """Prompt the user for input.

        Args:
            prompt (str): Message to display as the prompt.

        Returns:
            str: User's input.
        """
        return input(prompt)

    @staticmethod
    def printf(*args: Any) -> None:
        """Print the arguments to the screen.

        Args:
            *args (Any): Variable length argument list.
        """
        sys.stdout.write("".join(str(arg) for arg in args))

    @staticmethod
    def println(*args: Any) -> None:
        """Print the arguments to the screen, including an appended
        newline character.

        Args:
            *args (Any): Variable length argument list.
        """
        sys.stdout.write("".join(str(arg) for arg in args) + "\n")

    @staticmethod
    def to_home() -> None:
        """Move the cursor to the top-left corner of the screen."""
        sys.stdout.write("\033[H")

    @staticmethod
    def erase_to_line_end() -> None:
        """Erase from the cursor position to the end of the current line."""
        sys.stdout.write("\033[K")

    @staticmethod
    def erase_to_end() -> None:
        """Erase from the cursor position to the end of the screen."""
        sys.stdout.write("\033[J")

    @staticmethod
    def hide_cursor() -> None:
        """Hide the console cursor and flush output."""
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()

    @staticmethod
    def show_cursor() -> None:
        """Show the console cursor and flush output."""
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()

    def write_clear_lines(self, lines: Iterable[str], *, sep: str = "\n") -> None:
        """Write ``lines`` while clearing any trailing characters on each line.

        Args:
            lines (Iterable[str]): Lines to write to the screen.
            sep (str): Separator between lines. Defaults to ``"\\n"``.
        """
        for index, line in enumerate(lines):
            if index > 0:
                self.printf(sep)
            self.printf(line)
            self.erase_to_line_end()
