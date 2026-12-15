from collections.abc import Callable, Iterable, Iterator, Sequence
from typing import Literal

from ..components.base import Component
from ..components.layout import Layout
from ..components.style import Style
from ..components.widgets import Footer, Header, Items, Text
from ..menu.items import Item

Density = Literal["normal", "compact"]


class Composer:
    """Compose and render the visual structure of a menu.

    Args:
        layout (Layout | None): Custom layout configuration. Defaults
            to ``None``.
        style (Style | None): Custom style configuration. Defaults to
            ``None``.
        density (Density): Menu density spacing mode (``"normal"`` or
            ``"compact"``). Defaults to ``"normal"``.
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        density: Density = "normal",
    ) -> None:
        self._layout = Layout() if layout is None else layout
        self._style = Style() if style is None else style
        self._density = density

    @property
    def layout(self) -> Layout:
        """Layout: The base layout configuration."""
        return self._layout

    @property
    def style(self) -> Style:
        """Style: The base style configuration."""
        return self._style

    def _resolve_layout(self, layout: Layout | None) -> Layout:
        """Resolve and return a copy of the given or base layout."""
        return (self._layout if layout is None else layout).copy()

    def _resolve_style(self, style: Style | None) -> Style:
        """Resolve and return a copy of the given or base style."""
        return (self._style if style is None else style).copy()

    def _header(
        self,
        *,
        title: str | None = None,
        title_align: str = "center",
        subtitle: str | None = None,
        subtitle_align: str = "center",
        show_bottom: bool = True,
        layout: Layout | None = None,
        style: Style | None = None,
    ) -> Header:
        """Create a Header component instance."""
        return Header(
            layout=self._resolve_layout(layout),
            style=self._resolve_style(style),
            title=title,
            title_align=title_align,
            subtitle=subtitle,
            subtitle_align=subtitle_align,
            show_bottom=show_bottom,
        )

    def _text(
        self,
        *,
        text: str | None = None,
        text_align: str = "left",
        show_top: bool = False,
        show_bottom: bool = False,
        layout: Layout | None = None,
        style: Style | None = None,
    ) -> Text:
        """Create a Text component instance."""
        return Text(
            layout=self._resolve_layout(layout),
            style=self._resolve_style(style),
            text=text,
            text_align=text_align,
            show_top=show_top,
            show_bottom=show_bottom,
        )

    def _items(
        self,
        *,
        items: Sequence[Item],
        current_index: int = 0,
        align: str = "left",
        marker: str = ">",
        color_select: Callable[[str], str] | None = None,
        layout: Layout | None = None,
        style: Style | None = None,
    ) -> Items:
        """Create an Items component instance."""
        return Items(
            layout=self._resolve_layout(layout),
            style=self._resolve_style(style),
            items=items,
            current_index=current_index,
            align=align,
            marker=marker,
            color_select=color_select,
        )

    def _footer(
        self,
        *,
        layout: Layout | None = None,
        style: Style | None = None,
        text: str | None = None,
        text_align: str = "right",
        show_top: bool = False,
    ) -> Footer:
        """Create a Footer component instance."""
        return Footer(
            layout=self._resolve_layout(layout),
            style=self._resolve_style(style),
            text=text,
            text_align=text_align,
            show_top=show_top,
        )

    @staticmethod
    def render(sections: Iterable[Component]) -> Iterator[str]:
        """Render an iterable collection of components into a stream of
        strings.

        Args:
            sections (Iterable[Component]): Components to generate output
                from.

        Returns:
            Iterator[str]: Stream of generated lines or blocks.
        """
        for section in sections:
            yield from section.generate()

    def compose(
        self,
        *,
        title: str | None = None,
        subtitle: str | None = None,
        prologue: str | None = None,
        items: Sequence[Item] = (),
        current_index: int = 0,
        marker: str = ">",
        color_select: Callable[[str], str] | None = None,
        epilogue: str | None = None,
        footer: str | None = None,
        title_align: str = "center",
        subtitle_align: str = "center",
        items_align: str = "left",
        footer_align: str = "right",
    ) -> Iterator[str]:
        """Compose the complete menu layout and yield its rendered
        representation.

        Args:
            title (str | None): Main title of the menu. Defaults to
                ``None``.
            subtitle (str | None): Subtitle of the menu. Defaults to
                ``None``.
            prologue (str | None): Text displayed above the items.
                Defaults to ``None``.
            items (Sequence[Item]): Sequence of interactive menu items.
                Defaults to ``()``.
            current_index (int): Currently highlighted item index.
                Defaults to ``0``.
            marker (str): Selection indicator marker. Defaults to
                ``">"``.
            color_select (Callable[[str], str] | None): Style mapper for
                selected items. Defaults to ``None``.
            epilogue (str | None): Text displayed below the items.
                Defaults to ``None``.
            footer (str | None): Footer note text. Defaults to ``None``.
            title_align (str): Title alignment. Defaults to ``"center"``.
            subtitle_align (str): Subtitle alignment. Defaults to ``"left"``.
            items_align (str): Items alignment. Defaults to ``"left"``.
            footer_align (str): Footer alignment. Defaults to ``"right"``.

        Returns:
            Iterator[str]: Rendered visual elements of the menu.
        """
        sections: list[Component] = [
            self._header(
                title=title,
                title_align=title_align,
                subtitle=subtitle,
                subtitle_align=subtitle_align,
            )
        ]
        if prologue is not None:
            sections.append(self._text(text=prologue, show_bottom=True))
        sections.append(
            self._items(
                items=items,
                current_index=current_index,
                marker=marker,
                color_select=color_select,
            )
        )
        if epilogue is not None:
            sections.append(self._text(text=epilogue, show_top=True))
        sections.append(
            self._footer(
                text=footer, text_align=footer_align, show_top=footer is not None
            )
        )
        yield from self.render(sections)
