from __future__ import annotations

from collections.abc import Generator, Sequence
from typing import Any

from ..utils.data import calculate_column_widths, normalize_table_data
from ..utils.format import align_text
from .base import Component
from .layout import Layout
from .style import Style


class Table(Component):
    """Render tabular data as a bordered component.

    Args:
        data (dict[Any, Any] | Sequence[Any]): Table data. A dictionary
            is rendered as a two-column table. A sequence of dictionaries
            uses the dictionary keys as headers.
        layout (Layout | None): Layout configuration. Defaults to ``None``.
        style (Style | None): Visual style configuration. Defaults to
            ``None``.
        headers (Sequence[Any] | None): Optional table headers. When
            provided, these headers are used instead of inferred headers.
        headless (bool): Whether to render the table without headers.
            Defaults to ``False``.
        inner (bool): Whether to render horizontal separators between
            data rows. Defaults to ``False``.
        align (str): Cell content alignment. Supported values are
            ``"left"``, ``"center"``, and ``"right"``. Defaults to
            ``"left"``.
        title (str | None): Optional table title. Defaults to ``None``.

    Example:
        >>> table = Table(
        ...     data=[
        ...         ["Alice", 30],
        ...         ["Bob", 25],
        ...         ],
        ...     headers=["Name", "Age"],
        ... )
        >>> print(table.to_str())
        ┌─────────┬─────┐
        │ Name    │ Age │
        ├─────────┼─────┤
        │ Alice   │ 30  │
        │ Bob     │ 25  │
        └─────────┴─────┘
    """

    def __init__(
        self,
        data: dict[Any, Any] | Sequence[Any],
        layout: Layout | None = None,
        style: Style | None = None,
        headers: Sequence[Any] | None = None,
        headless: bool = False,
        inner: bool = False,
        align: str = "left",
        title: str | None = None,
        border: str | None = None,
    ) -> None:
        super().__init__(layout=layout, style=style)
        normalized_headers, rows = normalize_table_data(data)
        self.headers, self.rows = self._resolve_headers(
            inferred_headers=normalized_headers,
            rows=rows,
            headers=headers,
            headless=headless,
        )
        self.inner = inner
        self.align = align
        self.title = title
        if border is not None:
            self.style.border.set_style(border)
        self._column_widths = calculate_column_widths(self.rows, self.headers)

    @staticmethod
    def _resolve_headers(
        inferred_headers: Sequence[Any] | None,
        rows: Sequence[Sequence[Any]],
        headers: Sequence[Any] | None,
        headless: bool,
    ) -> tuple[list[Any] | None, list[Sequence[Any]]]:
        """Resolve explicit, inferred, or data-derived table headers."""
        rows = list(rows)
        if headless:
            return None, rows
        if headers is not None:
            return list(headers), rows
        if inferred_headers is not None:
            return list(inferred_headers), rows
        if not rows:
            return None, []
        return list(rows[0]), rows[1:]

    @property
    def _inner_width(self) -> int:
        """Return the visible width inside the table borders."""
        return (
            sum(self._column_widths)
            + self.padding.horizontal * len(self._column_widths)
            + max(0, len(self._column_widths) - 1)
        )

    @property
    def column_widths(self) -> list[int]:
        """Return the calculated visible width of each column.

        Returns:
            list[int]: Width of each table column in visible characters.
        """
        return self._column_widths.copy()

    def _cell(self, value: Any, width: int) -> str:
        """Render a single table cell.

        Args:
            value (Any): Cell value.
            width (int): Visible width allocated to the cell.

        Returns:
            str: Rendered table cell including its padding and border.
        """
        content = align_text(str(value), width=width, align=self.align)
        return (
            f"{self._border_color(self.border.vertical)}"
            f"{' ' * self.padding.left}"
            f"{content}"
            f"{' ' * self.padding.right}"
        )

    def _row(self, row: Sequence[Any]) -> str:
        """Render a data row.

        Args:
            row (Sequence[Any]): Row values.

        Returns:
            str: Rendered table row.
        """
        content = "".join(
            self._cell(value, self._column_widths[index])
            for index, value in enumerate(row)
        )
        return (
            f"{' ' * self.margin.left}"
            f"{content}"
            f"{self._border_color(self.border.vertical)}"
        )

    def _line(self, left: str, fill: str, intersection: str, right: str) -> str:
        """Render a horizontal table separator.

        Args:
            left (str): Left border character.
            fill (str): Horizontal border character.
            intersection (str): Column intersection character.
            right (str): Right border character.

        Returns:
            str: Rendered separator line.
        """
        columns = self._border_color(intersection).join(
            self._border_color(fill) * (width + self.padding.horizontal)
            for width in self._column_widths
        )
        return (
            f"{' ' * self.margin.left}"
            f"{self._border_color(left)}"
            f"{columns}"
            f"{self._border_color(right)}"
        )

    def _top_line(self) -> str:
        """Render the top border.

        Returns:
            str: Rendered top border.
        """
        return self._line(
            self.border.top_left,
            self.border.horizontal,
            self.border.horizontal_top,
            self.border.top_right,
        )

    def _middle_line(self) -> str:
        """Render the middle border.

        Returns:
            str: Rendered middle border.
        """
        return self._line(
            self.border.vertical_left,
            self.border.horizontal,
            self.border.intersection,
            self.border.vertical_right,
        )

    def _bottom_line(self) -> str:
        """Render the bottom border.

        Returns:
            str: Rendered bottom border.
        """
        return self._line(
            self.border.bottom_left,
            self.border.horizontal,
            self.border.horizontal_bottom,
            self.border.bottom_right,
        )

    def _title(self) -> Generator[str, None, None]:
        """Render the optional table title.

        Yields:
            str: Title rows.
        """
        if self.title is None:
            return
        yield (
            f"{' ' * self.margin.left}"
            f"{self._border_color(self.border.top_left)}"
            f"{self._border_color(self.border.horizontal) * self._inner_width}"
            f"{self._border_color(self.border.top_right)}"
        )

        yield (
            f"{' ' * self.margin.left}"
            f"{self._border_color(self.border.vertical)}"
            f"{align_text(self.title, self._inner_width, 'center')}"
            f"{self._border_color(self.border.vertical)}"
        )

    def generate(self) -> Generator[str, None, None]:
        """Generate the table output line by line.

        Yields:
            str: A line of rendered table output.
        """
        if not self.rows and not self.headers:
            return
        yield from self.add_margin_top()
        if self.title is not None:
            yield from self._title()
            yield self._middle_line()
        else:
            yield self._top_line()
        if self.headers is not None:
            yield self._row(self.headers)
            if self.rows:
                yield self._middle_line()
        for index, row in enumerate(self.rows):
            yield self._row(row)
            if self.inner and index < len(self.rows) - 1:
                yield self._middle_line()
        yield self._bottom_line()
        yield from self.add_margin_bottom()
