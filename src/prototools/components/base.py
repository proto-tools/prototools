from collections.abc import Callable, Iterator
from textwrap import dedent

from ..core.constants import (
    ORNATE_CONTENT_OFFSET,
    ORNATE_CONTENT_SPACING,
    ORNATE_EMPTY_LINE_OFFSET,
)
from ..utils.format import align_text, ansi_length, wrap_text
from .layout import Layout, Margin, Padding
from .style import Border, Style


class Component:
    """Base class for visual components.

    - ``Layout`` controls geometry and spacing.
    - ``Style`` controls visual appearance.

    Args:
        layout (Layout | None): Layout configuration. Defaults to a new
            ``Layout``.
        style (Style | None): Style configuration. Defaults to a new
            ``Style``.

    Example:

        >>> from prototools.components import Component
        >>> component = Component()
        >>> component.layout.dimension.width
        80
        >>> component.style.border.type
        'light'

    Note:
        Subclasses must implement :meth:`generate`::

            SubClassA.generate()
            SubClassB.generate()
            SubClassC.generate()
    """

    def __init__(
        self, layout: Layout | None = None, style: Style | None = None
    ) -> None:
        self.__layout = Layout() if layout is None else layout
        self.__style = Style() if style is None else style

    @property
    def layout(self) -> Layout:
        """Layout: The layout configuration of this component."""
        return self.__layout

    @property
    def style(self) -> Style:
        """Style: The style configuration of this component."""
        return self.__style

    @property
    def margin(self) -> Margin:
        """Margin: The margin configuration of this component."""
        return self.layout.margin

    @property
    def padding(self) -> Padding:
        """Padding: The padding configuration of this component."""
        return self.layout.padding

    @property
    def border(self) -> Border:
        """Border: The border configuration of this component."""
        return self.style.border

    @property
    def color(self) -> Callable[[str], str] | None:
        """Callable[[str], str] | None: The active color styling
        function.
        """
        return self.style.color

    def generate(self) -> Iterator[str]:
        """Generate the component output line by line.

        Yields:
            str: A line of rendered component output.

        Raises:
            NotImplementedError: Subclasses must implement this method.
        """
        raise NotImplementedError

    def to_str(self) -> str:
        """Render the component to a complete multi-line string.

        Returns:
            str: The fully rendered string representation of the
                component.
        """
        return "\n".join(self.generate())

    def _border_color(self, value: str) -> str:
        """Apply the component border color to a border fragment."""
        return self.style.apply_color(value)

    def _wrap_lines(self, text: str, width: int | None = None) -> Iterator[str]:
        """Wrap a multiline text block while preserving ANSI formatting."""
        width = self.layout.content_width if width is None else width
        yield from wrap_text(dedent(text), width=width)

    def _horizontal_line(self, left: str, right: str) -> str:
        """Build a raw horizontal border line with margins applied."""
        return (
            f"{' ' * self.margin.left}"
            f"{self._border_color(left)}"
            f"{self._border_color(self.border.horizontal) * self.layout.inner_width}"
            f"{self._border_color(right)}"
        )

    def add_row(self, content: str = "", align: str = "left") -> str:
        """Build a single component content row.

        Args:
            content (str): Content. Defaults to ``""``.
            align (str): Alignment of the content (``left``, ``center``,
                ``right``). Defaults to ``left``.

        Returns:
            str: A row of this component with the content.
        """
        content = align_text(content, self.layout.content_width, align)
        return (
            f"{' ' * self.margin.left}"
            f"{self._border_color(self.border.vertical)}"
            f"{' ' * self.padding.left}"
            f"{content}"
            f"{' ' * self.padding.right}"
            f"{self._border_color(self.border.vertical)}"
        )

    def add_content(
        self,
        text: str | None = None,
        align: str = "left",
        *,
        wrap: bool = False,
        padded: bool = False,
    ) -> Iterator[str]:
        """Yield text content rows based on formatting requirements.

        Args:
            text (str): Text content to render. Defaults to ``None``.
            align (str): Text alignment. Defaults to ``left``.
            wrap (bool): Whether to wrap multiline text. Defaults to
                ``False``.
            padded (bool): Whether to wrap the content inside empty
                padding rows. Defaults to ``False``.

        Yields:
            str: Formatted content rows.
        """
        if not text:
            return
        lines = list(self._wrap_lines(text)) if wrap else [text]
        if padded:
            yield self.add_row()
        for line in lines:
            yield self.add_row(content=line, align=align)

    def add_bottom_line(self) -> Iterator[str]:
        """Yield the bottom border line of the component.

        Yields:
            str: The rendered bottom border line.
        """
        yield self._horizontal_line(
            left=self.border.bottom_left, right=self.border.bottom_right
        )

    def add_top_line(self) -> Iterator[str]:
        """Yield the top border line of the component.

        Yields:
            str: The rendered top border line.
        """
        yield self._horizontal_line(
            left=self.border.top_left, right=self.border.top_right
        )

    def add_inner_line(self, show: bool = True) -> Iterator[str]:
        """Yield an inner horizontal divider line if enabled.

        Args:
            show (bool): Flag determining whether to yield the line.
                Defaults to ``True``.

        Yields:
            str: The rendered inner border line (if ``show`` is ``True``).
        """
        if show:
            yield self._horizontal_line(
                left=self.border.vertical_left,
                right=self.border.vertical_right,
            )

    def add_margin_top(self) -> Iterator[str]:
        """Yield blank rows corresponding to the top margin spacing.

        Yields:
            str: Empty margin lines.
        """
        yield from ("" for _ in range(self.margin.top))

    def add_margin_bottom(self) -> Iterator[str]:
        """Yield blank rows corresponding to the bottom margin spacing.

        Yields:
            str: Empty margin lines.
        """
        yield from ("" for _ in range(self.margin.bottom))

    def add_padding_top(self) -> Iterator[str]:
        """Yield structured empty rows corresponding to the top padding
        spacing.

        Yields:
            str: Formatted empty padding rows.
        """
        yield from (self.add_row() for _ in range(self.padding.top))

    def add_padding_bottom(self) -> Iterator[str]:
        """Yield structured empty rows corresponding to the bottom
        padding spacing.

        Yields:
            str: Formatted empty padding rows.
        """
        yield from (self.add_row() for _ in range(self.padding.bottom))

    def _ornate_width(self, *parts: str, offset: int = 0) -> int:
        """Return the available width after accounting for ANSI overhead."""
        ansi_overhead = sum(ansi_length(part) for part in parts)
        width = self.layout.border_width - ansi_overhead - offset
        if width < 0:
            raise ValueError("ornaments are wider than the available component width")
        return width

    def _ornate_content(
        self, text: str, left: str, right: str, align: str = "left"
    ) -> str:
        """Build an ornamental content line."""
        content_width = self._ornate_width(
            left, right, offset=ORNATE_CONTENT_OFFSET + ORNATE_CONTENT_SPACING
        )
        content = align_text(text, content_width, align)
        return (
            f"{' ' * self.margin.left}"
            f"{self._border_color(left)}"
            f" "
            f"{content}"
            f" "
            f"{self._border_color(right)}"
        )

    def _ornate_horizontal_line(
        self, outer_left: str, inner_left: str, inner_right: str, outer_right: str
    ) -> str:
        horizontal_width = self._ornate_width(
            outer_left,
            inner_left,
            inner_right,
            outer_right,
            offset=ORNATE_CONTENT_OFFSET,
        )
        return (
            f"{' ' * self.margin.left}"
            f"{self._border_color(outer_left)}"
            f" "
            f"{self._border_color(inner_left)}"
            f"{self._border_color(self.border.horizontal) * horizontal_width}"
            f"{self._border_color(inner_right)}"
            f" "
            f"{self._border_color(outer_right)}"
        )

    def _ornate_empty_line(self, left: str, right: str) -> str:
        """Build an ornamental empty transition line."""
        fill_width = self._ornate_width(left, right, offset=ORNATE_EMPTY_LINE_OFFSET)
        return (
            f"{' ' * self.margin.left}"
            f"{self._border_color(left)}"
            f"{' ' * fill_width}"
            f"{self._border_color(right)}"
        )
