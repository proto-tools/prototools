from __future__ import annotations

from collections.abc import Callable, Generator, Sequence
from typing import TYPE_CHECKING

from .base import Component
from .layout import Layout
from .style import Style

if TYPE_CHECKING:
    from ..menu.items import Item


class Box(Component):
    """Box component.

    Args:
        layout (Layout | None): Layout of the component. Defaults to
            ``None``.
        style (Style | None): Style of the component. Defaults to
            ``None``.
        title (str | None): Title of the header. Defaults to ``None``.
        title_align (str): Title alignment. Defaults to ``"center"``.
        subtitle (str | None): Subtitle of the header. Defaults to
            ``None``.
        subtitle_align (str): Subtitle alignment. Defaults to ``"left"``.
        text (str | None): Text to be displayed. Defaults to ``None``.
        text_align (str): Text alignment. Defaults to ``"left"``.

    Example:

        >>> t, s = "Prototools", "... faster development"
        >>> box = Box(title=t, subtitle=s, subtitle_align="right")
        >>> print(box.to_str())
        ┌─────────────────────────────────────────────────┐
        │                                                 │
        │                   Prototools                    │
        │                                                 │
        │                         ... faster development  │
        │                                                 │
        └─────────────────────────────────────────────────┘
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        title: str | None = None,
        title_align: str = "center",
        subtitle: str | None = None,
        subtitle_align: str = "left",
        text: str | None = None,
        text_align: str = "left",
    ) -> None:
        super().__init__(layout=layout, style=style)
        self.title = title
        self.title_align = title_align
        self.subtitle = subtitle
        self.subtitle_align = subtitle_align
        self.text = text
        self.text_align = text_align

    def generate(self) -> Generator[str, None, None]:
        """Generate the component output line by line.

        Yields:
            str: A line of rendered component output.
        """
        yield from self.add_margin_top()
        yield from self.add_top_line()
        yield from self.add_padding_top()
        yield from self.add_content(self.title, self.title_align)
        yield from self.add_content(self.subtitle, self.subtitle_align, padded=True)
        yield from self.add_content(self.text, self.text_align, wrap=True)
        yield from self.add_padding_bottom()
        yield from self.add_bottom_line()


class Header(Component):
    """Header component.

    Args:

        layout (Layout | None): Layout of the component. Defaults to
            ``None``.
        style (Style | None): Style of the component. Defaults to
            ``None``.
        title (str | None): Title of the header. Defaults to ``None``.
        title_align (str): Title alignment. Defaults to ``"center"``.
        subtitle (str | None): Subtitle of the header. Defaults to
            ``None``.
        subtitle_align (str): Subtitle alignment. Defaults to ``"center"``.
        show_bottom (bool): If ``True`` shows the bottom border. Defaults
            to ``True``.

    Example:

        >>> header = Header(title='Prototools', title_align="left")
        >>> print(header.to_str())
        ┌─────────────────────────────────────────────────┐
        │                                                 │
        │  ProtoTools                                     │
        │                                                 │
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        title: str | None = None,
        title_align: str = "center",
        subtitle: str | None = None,
        subtitle_align: str = "center",
        show_bottom: bool = True,
    ) -> None:
        super().__init__(layout=layout, style=style)
        self.title = title
        self.title_align = title_align
        self.subtitle = subtitle
        self.subtitle_align = subtitle_align
        self.show_bottom = show_bottom

    def generate(self) -> Generator[str, None, None]:
        """Generate the component output line by line.

        Yields:
            str: A line of rendered component output.
        """
        yield from self.add_margin_top()
        yield from self.add_top_line()
        yield from self.add_padding_top()
        yield from self.add_content(self.title, self.title_align)
        yield from self.add_content(self.subtitle, self.subtitle_align, padded=True)
        yield from self.add_padding_bottom()
        yield from self.add_inner_line(self.show_bottom)


class Text(Component):
    """Menu text block section.

    Args:
        layout (Layout | None): Layout of the component. Defaults to
            ``None``.
        style (Style | None): Style of the component. Defaults to
            ``None``.
        text (str | None): Text to be displayed. Defaults to ``None``.
        text_align (str): Text alignment. Defaults to ``"left"``.
        show_top (bool): If ``True`` shows the top border. Defaults to
            ``False``.
        show_bottom (bool): If ``True`` shows the bottom border. Defaults
            to ``False``.

    Example:

        >>> text = Text(text="This is a text section...")
        >>> print(text.to_str())
        │                                                 │
        │  This is a text section...                      │
        │                                                 │
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        text: str | None = None,
        text_align: str = "left",
        show_top: bool = False,
        show_bottom: bool = False,
    ) -> None:
        super().__init__(layout=layout, style=style)
        self.text = text
        self.text_align = text_align
        self.show_top = show_top
        self.show_bottom = show_bottom

    def generate(self) -> Generator[str, None, None]:
        """Generate the component output line by line.

        Yields:
            str: A line of rendered component output.
        """
        yield from self.add_inner_line(self.show_top)
        yield from self.add_padding_top()
        yield from self.add_content(self.text, self.text_align, wrap=True)
        yield from self.add_padding_bottom()
        yield from self.add_inner_line(self.show_bottom)


class Items(Component):
    """Component responsible for rendering a collection of menu items.

    Args:
        layout (Layout | None): Layout of the component. Defaults to
            ``None``.
        style (Style | None): Style of the component. Defaults to
            ``None``.
        items (Sequence[Item] | None): Items to render. Defaults to
            ``None``.
        current_index (int): Index of the currently highlighted item.
            Defaults to ``0``.
        align (str): Items alignment. Defaults to ``"left"``.
        marker (str): Selection marker prefix. Defaults to ``">"``.
        show_numbers (bool): Whether to display the item number before
            each item. Defaults to ``False``.
        color_select (Callable[[str], str] | None): Style color callback
            for selected items. Defaults to ``None``.

    Example:

        >>> options = [Item("Accounts"), Item("Transactions")]
        >>> items = Items(items=options)
        >>> print(items.to_str())
        │                                                 │
        │  > Accounts                                     │
        │    Transactions                                 │
        │                                                 │

    Example with item numbers:

        >>> items = Items(items=options, show_numbers=True)
        >>> print(items.to_str())
        │                                                 │
        │  > 1 - Accounts                                 │
        │    2 - Transactions                             │
        │
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        items: Sequence[Item] | None = None,
        current_index: int = 0,
        align: str = "left",
        marker: str = ">",
        show_numbers: bool = False,
        color_select: Callable[[str], str] | None = None,
    ) -> None:
        super().__init__(layout=layout, style=style)
        self.items = list(items) if items is not None else []
        self.current_index = current_index
        self.align = align
        self.marker = marker
        self.show_numbers = show_numbers
        self.color_select = color_select

    def generate(self) -> Generator[str, None, None]:
        """Generate the component output line by line.

        Yields:
            str: A line of rendered component output.
        """
        yield from self.add_padding_top()
        for index, item in enumerate(self.items):
            selected = index == self.current_index
            marker = self.marker if selected else " "
            if self.show_numbers:
                text = f"{marker} {index + 1} - {item.text}"
            else:
                text = f"{marker} {item.text}"
            if selected and self.color_select is not None:
                text = self.color_select(text)
            yield self.add_row(content=text, align=self.align)
        yield from self.add_padding_bottom()


class Footer(Component):
    """Footer component.

    Args:
        layout (Layout | None): Layout of the component. Defaults to
            ``None``.
        style (Style | None): Style of the component. Defaults to
            ``None``.
        text (str | None): Text to be displayed. Defaults to ``None``.
        text_align (str): Text alignment. Defaults to ``"right"``.
        show_top (bool): If ``True`` shows the top inner line. Defaults
            to ``False``.

    Example:

        >>> footer = Footer()
        >>> print(footer.to_str())
        │                                                 │
        └─────────────────────────────────────────────────┘
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        text: str | None = None,
        text_align: str = "right",
        show_top: bool = False,
    ) -> None:
        super().__init__(layout=layout, style=style)
        self.text = text
        self.text_align = text_align
        self.show_top = show_top

    def generate(self) -> Generator[str, None, None]:
        """Generate the component output line by line.

        Yields:
            str: A line of rendered component output.
        """
        yield from self.add_inner_line(self.show_top)
        yield from self.add_content(self.text, self.text_align)
        yield from self.add_bottom_line()
        yield from self.add_margin_bottom()


class Prompt(Component):
    """Menu prompt for user input.

    Args:
        layout (Layout | None): Layout of the component. Defaults to
            ``None``.
        style (Style | None): Style of the component. Defaults to
            ``None``.
        prompt (str): Prompt string. Defaults to ``"> "``.

    Note:

        The prompt (``>`` with a trailing space) is typically generated in a
        separate input flow line.

    Example:
        Script::

            from prototools.components.prompt import Prompt

            prompt = Prompt()
            print(prompt.to_str())

        Output::


            >
    """

    def __init__(
        self,
        layout: Layout | None = None,
        style: Style | None = None,
        prompt: str = "> ",
    ) -> None:
        super().__init__(layout=layout, style=style)
        self.prompt = prompt

    def generate(self) -> Generator[str, None, None]:
        """Generate the component output line by line.

        Yields:
            str: A line of rendered component output.
        """
        yield from self.add_margin_top()
        yield from self.add_content(self.prompt)
