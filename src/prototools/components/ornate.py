from __future__ import annotations

from collections.abc import Generator

from .base import Component
from .layout import Layout
from .style import Style


class OrnateBox(Component):
    """A component with decorative ornaments surrounding its content.

    ``OrnateBox`` extends :class:`Component` with an additional decorative
    layer around the standard component border. It optionally supports a
    title, body text, and footer, each with independent alignment.

    Args:
        layout (Layout | None): Layout configuration for the component.
            Defaults to ``None``, which creates a default ``Layout``.
        style (Style | None): Style configuration for the component.
            Defaults to ``None``, which creates a default ``Style``.
        title (str): Optional title displayed between the top
            ornament and the component content. Defaults to ``""``.
        title_align (str): Horizontal alignment of the title. Supported
            values are ``"left"``, ``"center"``, and ``"right"``.
            Defaults to ``"left"``.
        text (str | None): Optional body text displayed inside the
            component. Defaults to ``None``.
        text_align (str): Horizontal alignment of the body text.
            Supported values are ``"left"``, ``"center"``, and ``"right"``.
            Defaults to ``"center"``.
        footer (str): Optional footer displayed between the body
            content and the down ornament. Defaults to ``""``.
        footer_align (str): Horizontal alignment of the footer.
            Supported values are ``"left"``, ``"center"``, and ``"right"``.
            Defaults to ``"right"``.

    Example:
        Create an ornate box with a title, body text, and footer:

        >>> body = '''Semigraphics widely used in text user interfaces
        ...     to draw various geometric frames and boxes '''
        >>> box = OrnateBox(
        ...     title="Box-drawing characters",
        ...     text=body,
        ...     footer="source: Wikipedia",
        ...     title_align="center",
        ...     footer_align="right",
        )
        >>> print(box.to_str())
          ┌─┐ ┌─────────────────────────────────────────────┐ ┌─┐
          └─┼─┘           Box-drawing characters            └─┼─┘
          ┌─┘                                                 └─┐
          │                                                     │
          │  Semigraphics widely used in text user interfaces   │
          │  to draw various geometric frames and boxes.        │
          │                                                     │
          └─┐                                                 ┌─┘
          ┌─┼─┐                           source: Wikipedia ┌─┼─┐
          └─┘ └─────────────────────────────────────────────┘ └─┘

    Note:
        The decorative ornaments are positioned outside the component's
        normal border geometry. Their width is calculated independently
        from the component's regular padding and content width.
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        *,
        title: str = "",
        title_align: str = "center",
        text: str | None = None,
        text_align: str = "left",
        footer: str = "",
        footer_align: str = "right",
    ) -> None:
        super().__init__(layout=layout, style=style)
        self.title = title
        self.title_align = title_align
        self.text = text
        self.text_align = text_align
        self.footer = footer
        self.footer_align = footer_align

    def generate(self) -> Generator[str, None, None]:
        """Generate the rendered ornate box line by line.

        Yields:
            str: A single rendered line of the ornate box at a time.
        """
        b = self.border
        top = f"{b.top_left}{b.horizontal}{b.top_right}"
        down = f"{b.bottom_left}{b.horizontal}{b.bottom_right}"
        title_ornament = (
            f"{b.bottom_left}{b.horizontal}{b.intersection}"
            f"{b.horizontal}{b.bottom_right}"
        )
        footer_ornament = (
            f"{b.top_left}{b.horizontal}{b.intersection}{b.horizontal}{b.top_right}"
        )
        yield from self.add_margin_top()
        yield self._ornate_horizontal_line(top, b.top_left, b.top_right, top)
        yield self._ornate_content(
            self.title, title_ornament, title_ornament, self.title_align
        )
        yield self._ornate_empty_line(
            f"{b.top_left}{b.horizontal}{b.bottom_right}",
            f"{b.bottom_left}{b.horizontal}{b.top_right}",
        )
        yield from self.add_padding_top()
        yield from self.add_content(self.text, self.text_align, wrap=True)
        yield from self.add_padding_bottom()
        yield self._ornate_empty_line(
            f"{b.bottom_left}{b.horizontal}{b.top_right}",
            f"{b.top_left}{b.horizontal}{b.bottom_right}",
        )
        yield self._ornate_content(
            self.footer, footer_ornament, footer_ornament, self.footer_align
        )
        yield self._ornate_horizontal_line(down, b.bottom_left, b.bottom_right, down)
        yield from self.add_margin_bottom()
