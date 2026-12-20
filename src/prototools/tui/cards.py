from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from typing_extensions import List

from ..components.style import Border, Style
from ..utils.format import text_width
from .models import Figure

if TYPE_CHECKING:
    from .canvas import Canvas


@dataclass(slots=True)
class Card(Figure):
    """Bordered rectangular card drawn onto a :class:`Canvas`.

    Args:
        x (int): Left column coordinate.
        y (int): Top row coordinate.
        width (int): Card width in grid cells. Defaults to ``6``.
        height (int): Card height in grid cells. Defaults to ``3``.
        rounded (bool): Whether to use ``"rounded"`` corners when
            ``border`` is not provided. Defaults to ``False``.
        border (Border | str | None): Optional border instance or style name.
        style (Style | None): Optional visual style for border rendering.
        color (Colorizer): Optional colorizer override for borders.
    """

    width: int = 6
    height: int = 3
    rounded: bool = False
    border: Border | str | None = None
    style: Style | None = field(default=None, repr=False)

    def resolve_style(self) -> Style:
        """Build a resolved :class:`Style` combining ``style``, ``border``,
        ``rounded``, and ``color``.

        Returns:
            Style: Resolved style instance for rendering.
        """
        resolved = self.style.copy() if self.style is not None else Style()
        if isinstance(self.border, Border):
            resolved.border = Border(self.border.type)
        elif isinstance(self.border, str):
            resolved.set_border(self.border)
        elif self.rounded:
            resolved.set_border("rounded")
        if self.color is not None:
            resolved.color = self.color
        return resolved

    def _horizontal_fill(self, active: Style) -> str:
        """Return a 2-cell horizontal border segment with style applied."""
        glyph = active.border.horizontal
        segment = glyph[:2] if len(glyph) >= 2 else glyph * 2
        return active.apply_color(segment)

    def _cap(self, active: Style, glyph: str, *, trailing_bar: bool = False) -> str:
        """Format a corner, vertical, or intersection glyph for 2-cell alignment."""
        if len(glyph) >= 2:
            return active.apply_color(glyph)
        if trailing_bar:
            plain_bar = active.border.horizontal
            fill_char = plain_bar[:2] if len(plain_bar) >= 2 else plain_bar * 2
            formatted = f"{glyph}{fill_char[0]}"
            return active.apply_color(formatted) if active.color else formatted
        return active.apply_color(f"{glyph} ")

    def _draw_horizontal_bar(
        self,
        canvas: Canvas,
        active: Style,
        row_y: int,
        left_glyph: str,
        right_glyph: str,
        span: int,
    ) -> None:
        """Draw a horizontal border or divider across ``span`` cells."""
        if span <= 0:
            return
        left = self._cap(active, left_glyph, trailing_bar=True)
        right = self._cap(active, right_glyph)
        mid = self._horizontal_fill(active)
        canvas._draw_at(self.x, row_y, left)
        for col in range(1, span):
            canvas._draw_at(self.x + col, row_y, mid)
        canvas._draw_at(self.x + span, row_y, right)

    def _draw_content_line(
        self, canvas: Canvas, active: Style, row_y: int, right_x: int, text: str = ""
    ) -> None:
        """Draw left and right vertical borders around optional ``text``."""
        vertical = self._cap(active, active.border.vertical)
        canvas._draw_at(self.x, row_y, vertical)
        if text:
            canvas.write_at(self.x + 1, row_y, text)
        canvas._draw_at(right_x, row_y, vertical)

    def draw(self, canvas: Canvas) -> None:
        """Render the card onto ``canvas``.

        Args:
            canvas (Canvas): Target drawing surface.
        """
        if self.width <= 1 or self.height <= 1:
            return
        active = self.resolve_style()
        b = active.border
        span = self.width - 1
        bottom_y = self.y + self.height - 1
        right_x = self.x + span
        self._draw_horizontal_bar(canvas, active, self.y, b.top_left, b.top_right, span)
        for row in range(self.y + 1, bottom_y):
            self._draw_content_line(canvas, active, row, right_x)
        self._draw_horizontal_bar(
            canvas, active, bottom_y, b.bottom_left, b.bottom_right, span
        )


@dataclass(slots=True)
class TextCard(Card):
    """Single-line bordered card displaying ``text``.

    Args:
        x (int): Left column coordinate.
        y (int): Top row coordinate.
        text (str): Text shown inside the card. Defaults to ``""``.
        rounded (bool): Whether to use rounded corners. Defaults to
            ``False``.
        border (Border | str | None): Optional border instance or style name.
        style (Style | None): Optional visual style for border rendering.
        color (Colorizer): Optional colorizer override for borders.
    """

    text: str = ""

    def __post_init__(self) -> None:
        self.width = max(3, (text_width(self.text) // 2) + 3)
        self.height = 3

    def draw(self, canvas: Canvas) -> None:
        """Render the text card onto ``canvas``.

        Args:
            canvas (Canvas): Target drawing surface.
        """
        super(TextCard, self).draw(canvas)
        canvas.write_at(self.x + 1, self.y + 1, self.text)


@dataclass(slots=True)
class ListCard(Card):
    """Bordered card rendering a vertical list of ``items``.

    Args:
        x (int): Left column coordinate.
        y (int): Top row coordinate.
        items (Sequence[str]): Lines rendered inside the card. Defaults to
            an empty tuple.
        rounded (bool): Whether to use rounded corners. Defaults to
            ``False``.
        border (Border | str | None): Optional border instance or style name.
        style (Style | None): Optional visual style for border rendering.
        color (Colorizer): Optional colorizer override for borders.
    """

    items: Sequence[str] = ()

    def __post_init__(self) -> None:
        max_w = max((text_width(str(item)) for item in self.items), default=0)
        self.width = max(3, ((max_w + 2) // 2) + 2)
        self.height = len(self.items) + 2

    def draw(self, canvas: Canvas) -> None:
        """Render the list card onto ``canvas``.

        Args:
            canvas (Canvas): Target drawing surface.
        """
        super(ListCard, self).draw(canvas)
        for idx, item in enumerate(self.items):
            canvas.write_at(self.x + 1, self.y + idx + 1, str(item))


@dataclass(slots=True)
class UmlCard(Card):
    """UML class card with class name, attributes, and methods sections.

    Args:
        x (int): Left column coordinate.
        y (int): Top row coordinate.
        name (str): Class name displayed in the header section. Defaults to
            ``""``.
        attributes (Sequence[str]): Attribute entries. Defaults to an empty
            tuple.
        methods (Sequence[str]): Method entries. Defaults to an empty
            tuple.
        rounded (bool): Whether to use rounded corners. Defaults to
            ``False``.
        border (Border | str | None): Optional border instance or style name.
        style (Style | None): Optional visual style for border rendering.
        color (Colorizer): Optional colorizer override for borders.
    """

    name: str = ""
    attributes: Sequence[str] = ()
    methods: Sequence[str] = ()

    def __post_init__(self) -> None:
        max_attr = max((text_width(str(a)) for a in self.attributes), default=0)
        max_method = max((text_width(str(m)) for m in self.methods), default=0)
        max_label = max(max_attr, max_method, text_width(self.name))
        self.width = max(3, (max_label // 2) + 2)
        self.height = len(self.attributes) + len(self.methods) + 5

    def draw(self, canvas: Canvas) -> None:
        """Render the UML card onto ``canvas``.

        Args:
            canvas (Canvas): Target drawing surface.
        """
        active = self.resolve_style()
        b = active.border
        span = self.width
        right_x = self.x + span
        name_y = self.y + 1
        attr_div_y = self.y + 2
        attr_start_y = self.y + 3
        method_div_y = attr_start_y + len(self.attributes)
        method_start_y = method_div_y + 1
        bottom_y = method_start_y + len(self.methods)
        self._draw_horizontal_bar(canvas, active, self.y, b.top_left, b.top_right, span)
        self._draw_content_line(canvas, active, name_y, right_x, self.name)
        self._draw_horizontal_bar(
            canvas, active, attr_div_y, b.vertical_left, b.vertical_right, span
        )
        for offset, attr in enumerate(self.attributes):
            self._draw_content_line(
                canvas, active, attr_start_y + offset, right_x, str(attr)
            )
        self._draw_horizontal_bar(
            canvas, active, method_div_y, b.vertical_left, b.vertical_right, span
        )
        for offset, method in enumerate(self.methods):
            self._draw_content_line(
                canvas, active, method_start_y + offset, right_x, str(method)
            )
        self._draw_horizontal_bar(
            canvas, active, bottom_y, b.bottom_left, b.bottom_right, span
        )
