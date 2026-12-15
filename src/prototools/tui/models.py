from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

type Colorizer = Callable[[str], str] | None


def default_colorizer(text: str) -> str:
    """Return ``text`` unchanged when no colorizer is configured.

    Args:
        text (str): Input string.

    Returns:
        str: Original string unchanged.
    """
    return text


def max_item_length(sequence: Sequence[Any], fallback: int = 0) -> int:
    """Return the maximum string length among items in ``sequence``.

    Args:
        sequence (Sequence[Any]): Items to measure.
        fallback (int): Value returned when ``sequence`` is empty.
            Defaults to ``0``.

    Returns:
        int: Maximum string length or ``fallback``.
    """
    if not sequence:
        return fallback
    return max(len(str(item)) for item in sequence)


@dataclass(slots=True)
class Figure:
    """Base geometric figure positioned on a 2D terminal grid.

    Args:
        x (int): Horizontal coordinate.
        y (int): Vertical coordinate.
        color (Colorizer): Optional colorizer applied to drawn cells.
            Defaults to ``None``.
    """

    x: int
    y: int
    color: Colorizer = None

    def move(self, dx: int, dy: int) -> None:
        """Translate the figure by ``(dx, dy)``.

        Args:
            dx (int): Horizontal delta.
            dy (int): Vertical delta.
        """
        self.x += dx
        self.y += dy

    def change_color(self, color: Colorizer) -> None:
        """Update the figure colorizer.

        Args:
            color (Colorizer): New colorizer function or ``None``.
        """
        self.color = color

    def get_pos(self) -> list[tuple[int, int]]:
        """Return all ``(x, y)`` coordinates occupied by the figure.

        Raises:
            NotImplementedError: Subclasses must implement this method.
        """
        raise NotImplementedError


@dataclass(slots=True)
class Rectangle(Figure):
    """Rectangular outline figure.

    Args:
        x (int): Left coordinate.
        y (int): Top coordinate.
        width (int): Width in grid cells. Defaults to ``1``.
        height (int): Height in grid cells. Defaults to ``1``.
        color (Colorizer): Optional colorizer function.
    """

    width: int = 1
    height: int = 1

    def get_pos(self) -> list[tuple[int, int]]:
        """Return perimeter coordinates of the rectangle.

        Returns:
            list[tuple[int, int]]: Occupied grid coordinates.
        """
        if self.width <= 0 or self.height <= 0:
            return []
        positions: list[tuple[int, int]] = []
        right = self.x + self.width - 1
        bottom = self.y + self.height - 1
        for x in range(self.x, self.x + self.width):
            positions.append((x, self.y))
            if bottom != self.y:
                positions.append((x, bottom))
        for y in range(self.y + 1, bottom):
            positions.append((self.x, y))
            if right != self.x:
                positions.append((right, y))
        return positions


@dataclass(slots=True)
class Triangle(Figure):
    """Triangular outline figure.

    Args:
        x (int): Left coordinate.
        y (int): Top coordinate.
        side (int): Side length in grid cells. Defaults to ``1``.
        color (Colorizer): Optional colorizer function.
    """

    side: int = 1

    def get_pos(self) -> list[tuple[int, int]]:
        """Return outline coordinates of the triangle.

        Returns:
            list[tuple[int, int]]: Occupied grid coordinates.
        """
        if self.side <= 0:
            return []
        positions: list[tuple[int, int]] = []
        base_y = self.y + self.side - 1
        for offset in range(self.side * 2 - 1):
            positions.append((self.x + offset, base_y))
        for step in range(1, self.side):
            positions.append((self.x + step, base_y - step))
            positions.append((self.x + step + self.side - 2, self.y + step - 1))
        return positions


@dataclass(slots=True)
class Circle(Figure):
    """Approximate circle outline figure on a discrete grid.

    Args:
        x (int): Left coordinate of the bounding box.
        y (int): Top coordinate of the bounding box.
        r (int): Radius in grid cells. Defaults to ``1``.
        color (Colorizer): Optional colorizer function.
    """

    r: int = 1

    def get_pos(self) -> list[tuple[int, int]]:
        """Return coordinates near the radius boundary.

        Returns:
            list[tuple[int, int]]: Occupied grid coordinates.
        """
        if self.r < 0:
            return []
        center_x = self.x + self.r
        center_y = self.y + self.r
        span = self.r * 2 + 1
        positions: list[tuple[int, int]] = []
        for cx in range(self.x, self.x + span):
            for cy in range(self.y, self.y + span):
                dist = ((cx - center_x) ** 2 + (cy - center_y) ** 2) ** 0.5
                if self.r - 0.5 < dist < self.r + 0.5:
                    positions.append((cx, cy))
        return positions
