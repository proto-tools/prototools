from __future__ import annotations

import sys
from collections.abc import Callable, Iterable, Iterator
from itertools import cycle

from ..colors import Color, create_color

type Colorizer = Color | None


class ProgressBar:
    """Render and manage a terminal progress bar."""

    _SPIN_FRAMES = ("▁▃▅", "▃▁▃", "▅▃▁", "▃▅▃")

    def __init__(
        self,
        total: int,
        *,
        width: int = 40,
        prefix: str = "",
        spinner: bool = True,
        percentage: bool = True,
        units: bool = True,
        fg: Colorizer = None,
        bg: Colorizer = None,
        spinner_color: Colorizer = None,
    ) -> None:
        if total < 0:
            raise ValueError("total must be >= 0")
        if width <= 0:
            raise ValueError("width must be > 0")
        self.total = total
        self.width = width
        self.prefix = prefix
        self.spinner = spinner
        self.percentage = percentage
        self.units = units
        self._fg = self._resolve_color(fg)
        self._bg = self._resolve_color(bg)
        self._spinner_color = self._resolve_color(spinner_color)
        self._frames = cycle(
            self._spinner_color(frame) if self._spinner_color is not None else frame
            for frame in self._SPIN_FRAMES
        )

    @staticmethod
    def _resolve_color(color: Colorizer) -> Callable[[str], str] | None:
        """Normalize a color into a callable colorizer."""
        if color is None:
            return None
        if callable(color):
            return color
        return create_color(color)

    @staticmethod
    def _apply(text: str, color: Callable[[str], str] | None) -> str:
        """Apply a colorizer when one is configured."""
        return color(text) if color is not None else text

    def render(self, count: int) -> str:
        """Render the progress bar for ``count`` completed items."""
        count = max(0, min(count, self.total))
        if self.total == 0:
            ratio = 1.0
        else:
            ratio = count / self.total
        completed = round(self.width * ratio)
        remaining = self.width - completed
        percent = int(ratio * 100)
        block = self._apply("█", self._fg) * completed
        empty = self._apply("░", self._bg) * remaining
        spinner = ""
        if self.spinner and count < self.total:
            spinner = next(self._frames)
        elif self.spinner:
            spinner = "   "
        if self.percentage and self.units:
            status = f"{count:02}/{self.total:02} [{percent:02}]%"
        elif self.percentage:
            status = f"[{percent:02}]%"
        elif self.units:
            status = f"{count:02}/{self.total:02}"
        else:
            status = ""
        parts = [f"{self.prefix}{block}{empty}|"]
        if status:
            parts.append(f" {status}")
        if spinner:
            parts.append(f" {spinner}")
        return "".join(parts)

    def update(self, count: int) -> None:
        """Write the current progress state to stdout."""
        sys.stdout.write(f"{self.render(count)}\r")
        sys.stdout.flush()

    def finish(self) -> None:
        """Finish the progress bar and move to the next line."""
        sys.stdout.write("\n")
        sys.stdout.flush()


def progressbar(
    iterable: Iterable,
    *,
    width: int = 40,
    prefix: str = "",
    spinner: bool = True,
    spinner_color: Colorizer = None,
    bg: Colorizer = None,
    fg: Colorizer = None,
    percentage: bool = True,
    units: bool = True,
) -> Iterator:
    """Iterate over ``iterable`` while displaying a progress bar.

    Args:
        iterable: Iterable whose progress should be displayed.
        width: Width of the visual progress bar.
        prefix: Text displayed before the bar.
        spinner: Whether to display an animated spinner.
        spinner_color: Color applied to the spinner.
        bg: Color applied to the uncompleted portion.
        fg: Color applied to the completed portion.
        percentage: Whether to display the percentage.
        units: Whether to display ``current/total``.

    Example:
        >>> for item in progressbar(range(50)):
        ...     process(item)
        ████████████████████████████░░░░░░░░░░| 41/50 [82]% ▃▁▃
    """
    items = list(iterable)
    progress = ProgressBar(
        len(items),
        width=width,
        prefix=prefix,
        spinner=spinner,
        percentage=percentage,
        units=units,
        fg=fg,
        bg=bg,
        spinner_color=spinner_color,
    )
    progress.update(0)
    for count, item in enumerate(items, start=1):
        yield item
        progress.update(count)
    progress.finish()
