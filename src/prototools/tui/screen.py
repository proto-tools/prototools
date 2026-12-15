from __future__ import annotations

from collections.abc import Callable, Sequence

from ..core.screen import Screen
from ..keyboard.base import Keyboard
from ..keyboard.navigation import arrow_movement
from .models import Figure, default_colorizer


class ScreenCanvas:
    """Interactive terminal screen that animates and moves figures in place.

    Args:
        width (int): Screen width in cells. Defaults to ``80``.
        height (int): Screen height in cells. Defaults to ``40``.
        screen (Screen | None): Optional :class:`Screen` instance used for
            terminal output. Defaults to ``None``.
    """

    def __init__(
        self,
        width: int = 80,
        height: int = 40,
        screen: Screen | None = None,
    ) -> None:
        self.width = width
        self.height = height
        self.screen = Screen(width=width, height=height) if screen is None else screen
        self.figures: list[Figure] = []
        self.canvas: list[list[str]] = []
        self.clear_canvas()

    def clear_canvas(self) -> None:
        """Reset the internal grid to spaces."""
        self.canvas = [[" " for _ in range(self.width)] for _ in range(self.height)]

    def add_figures(self, figures: Sequence[Figure]) -> None:
        """Replace active figures with a copy of ``figures``.

        Args:
            figures (Sequence[Figure]): Figures to render.
        """
        self.figures = list(figures)

    def render_frame(self) -> str:
        """Build the current grid string without writing to output.

        Returns:
            str: Rendered grid rows joined by newlines.
        """
        self.clear_canvas()
        for figure in self.figures:
            colorize = figure.color if figure.color is not None else default_colorizer
            for x, y in figure.get_pos():
                if 0 <= y < self.height and 0 <= x < self.width:
                    self.canvas[y][x] = colorize("*")
        return "\n".join(" ".join(row) for row in self.canvas)

    def refresh(self, *, animate: bool = True) -> None:
        """Redraw all active figures in place on the terminal.

        Args:
            animate (bool): Whether to reposition at home and clear each
                line before redrawing. Defaults to ``True``.
        """
        frame = self.render_frame()
        if animate:
            self.screen.to_home()
            self.screen.write_clear_lines(frame.splitlines())
            self.screen.erase_to_end()
            self.screen.println()
        else:
            self.screen.println(frame)
        self.screen.flush()

    def keyboard_press(
        self,
        figure: Figure,
        event: str | bytes,
        *,
        on_refresh: Callable[[], None] | None = None,
        animate: bool = True,
    ) -> None:
        """Apply a keyboard event to ``figure`` and animate the updated frame.

        Args:
            figure (Figure): Target figure to move.
            event (str | bytes): Raw key or action event.
            on_refresh (Callable[[], None] | None): Optional callback run
                before redrawing.
            animate (bool): Whether to overwrite in place using cursor home.
                Defaults to ``True``.
        """
        action = Keyboard.action(event) if isinstance(event, (str, bytes)) else event
        arrow_movement(action, figure.move)
        if on_refresh is not None:
            on_refresh()
        self.refresh(animate=animate)

    def move(
        self,
        figure: Figure,
        *,
        keyboard: type[Keyboard] = Keyboard,
        on_start: Callable[[], None] | None = None,
        on_end: Callable[[], None] | None = None,
        on_refresh: Callable[[], None] | None = None,
        animate: bool = True,
    ) -> None:
        """Run an interactive movement loop until escape or ``q`` is pressed.

        Args:
            figure (Figure): Target figure controlled by the user.
            keyboard (type[Keyboard]): Keyboard class used for input.
            on_start (Callable[[], None] | None): Optional setup callback.
            on_end (Callable[[], None] | None): Optional cleanup callback.
            on_refresh (Callable[[], None] | None): Optional callback run
                on each redraw.
            animate (bool): Whether to animate in place instead of appending
                new frames below. Defaults to ``True``.
        """
        if animate:
            self.screen.clear()
            self.screen.to_home()
            self.screen.flush()
            self.screen.hide_cursor()
        if on_start is not None:
            on_start()
        self.refresh(animate=animate)
        try:
            while True:
                key = keyboard.read()
                if keyboard.is_escape(key) or key in ("q", b"q"):
                    break
                self.keyboard_press(
                    figure,
                    key,
                    on_refresh=on_refresh,
                    animate=animate,
                )
        finally:
            if on_end is not None:
                on_end()
            if animate:
                self.screen.show_cursor()
