from __future__ import annotations

from collections.abc import Iterator
from typing import Protocol, runtime_checkable

from .models import Figure, default_colorizer


@runtime_checkable
class Drawable(Protocol):
    """Protocol for objects that render themselves onto a :class:`Canvas`."""

    def draw(self, canvas: Canvas) -> None:
        """Render this object onto ``canvas``."""


class Canvas:
    """Grid-based terminal drawing surface for figures and drawable objects.

    Args:
        width (int): Number of cell columns. Defaults to ``40``.
        height (int): Number of cell rows. Defaults to ``20``.
        bg (str | None): Background cell string. Defaults to ``"  "``.

    Example:
        Script::

            from prototools.tui.canvas import Canvas
            from prototools.tui.cards import TextCard

            canvas = Canvas(width=20, height=6)
            canvas.draw(TextCard(x=1, y=1, text="Prototools", rounded=True))
            canvas.show()
    """

    def __init__(
        self,
        width: int = 40,
        height: int = 20,
        bg: str | None = None,
    ) -> None:
        self.w = width
        self.h = height
        self.bg = "  " if bg is None else bg
        self._canvas: list[list[str]] = []
        self.clear_canvas()

    def set_dimensions(self, width: int, height: int, space: int | None = None) -> None:
        """Resize the canvas and reset its background cells.

        Args:
            width (int): New width in columns.
            height (int): New height in rows.
            space (int | None): When not ``None``, uses single-space
                background ``" "`` instead of ``"  "``.
        """
        self.w = width
        self.h = height
        self.bg = " " if space is not None else "  "
        self.clear_canvas()

    def clear_canvas(self) -> None:
        """Fill the canvas grid with the configured background."""
        self._canvas = [[self.bg for _ in range(self.w)] for _ in range(self.h)]

    def _draw_at(self, x: int, y: int, text: str = "* ") -> None:
        """Draw a string starting at cell coordinate ``(x, y)``."""
        if not 0 <= y < self.h:
            return
        chunks = [text[i : i + 2] for i in range(0, len(text), 2)]
        for offset, chunk in enumerate(chunks):
            col = x + offset
            if not 0 <= col < self.w:
                continue
            cell = chunk if len(chunk) == 2 else f"{chunk} "
            self._canvas[y][col] = cell

    def write_at(self, x: int, y: int, text: str) -> None:
        """Write ``text`` at coordinate ``(x, y)``.

        Args:
            x (int): Starting column index.
            y (int): Row index.
            text (str): Text to draw.
        """
        self._draw_at(x, y, text)

    def draw(self, target: Figure | Drawable, char: str = "*") -> None:
        """Draw a :class:`Drawable` object or a geometric :class:`Figure`.

        Args:
            target (Figure | Drawable): Object to render onto the canvas.
            char (str): Cell character used for geometric figures.
                Defaults to ``"*"``.
        """
        if isinstance(target, Drawable):
            target.draw(self)
            return
        colorize = target.color if target.color is not None else default_colorizer
        for px, py in target.get_pos():
            self._draw_at(px, py, colorize(char))

    def draw_figure(self, figure: Figure | Drawable, char: str = "*") -> None:
        """Alias for :meth:`draw` for figure rendering compatibility.

        Args:
            figure (Figure | Drawable): Figure or drawable object to render.
            char (str): Cell character used for geometric figures.
                Defaults to ``"*"``.
        """
        self.draw(figure, char=char)

    def _generate(self) -> Iterator[list[str]]:
        """Yield rows of the canvas."""
        yield from self._canvas

    def show(self) -> None:
        """Print the rendered canvas to standard output."""
        print("\n".join("".join(row) for row in self._generate()))

    def __str__(self) -> str:
        return f"{self.w}x{self.h}"
