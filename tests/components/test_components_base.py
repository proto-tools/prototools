from collections.abc import Generator

import pytest

from prototools.components.base import Component
from prototools.components.layout import Dimension, Layout, Margin, Padding
from prototools.components.style import Border, Style
from prototools.core.constants import (
    ORNATE_CONTENT_OFFSET,
    ORNATE_CONTENT_SPACING,
    ORNATE_EMPTY_LINE_OFFSET,
)
from prototools.utils.format import ansi_length, strip_ansi


class DummyComponent(Component):
    """Concrete test component for the Component base class."""

    def generate(self) -> Generator[str, None, None]:
        yield from self.add_top_line()
        yield from self.add_row("test")
        yield from self.add_bottom_line()


def test_component_initialization() -> None:
    """Verify that the component initializes with default values."""
    component = DummyComponent()
    assert isinstance(component.layout, Layout)
    assert isinstance(component.style, Style)


def test_component_properties() -> None:
    """Verify correct access to delegated properties."""
    layout = Layout(margin=Margin.default(), padding=Padding.default())
    style = Style(border=Border(type="light"))
    component = DummyComponent(layout=layout, style=style)
    assert component.margin.top == 1
    assert component.padding.left == 2
    assert component.border.type == "light"
    assert component.layout == layout
    assert component.style == style


def test_component_defaults():
    component = Component()
    assert isinstance(component.layout, Layout)
    assert isinstance(component.style, Style)


def test_component_accepts_layout():
    layout = Layout(
        dimension=Dimension(width=100, height=50),
        margin=Margin(left=1, top=2, right=3, bottom=4),
        padding=Padding(left=5, top=6, right=7, bottom=8),
    )
    component = Component(layout=layout)
    assert component.layout is layout


def test_component_accepts_style():
    style = Style(border=Border("ascii"))
    component = Component(style=style)
    assert component.style is style


def test_component_margin_property():
    layout = Layout(margin=Margin(left=1, top=2, right=3, bottom=4))
    component = Component(layout=layout)
    assert component.margin is layout.margin


def test_component_padding_property():
    layout = Layout(padding=Padding(left=1, top=2, right=3, bottom=4))
    component = Component(layout=layout)
    assert component.padding is layout.padding


def test_component_border_property():
    style = Style(border=Border("ascii"))
    component = Component(style=style)
    assert component.border is style.border


def test_component_color_property():
    color = lambda value: f"<{value}>"
    style = Style(color=color)
    component = Component(style=style)
    assert component.color is color


def test_component_generate_raises_not_implemented_error():
    component = Component()
    with pytest.raises(NotImplementedError):
        next(component.generate())


def test_component_to_str():
    class TestComponent(Component):
        def generate(self):
            yield "first"
            yield "second"
            yield "third"

    component = TestComponent()
    assert component.to_str() == "first\nsecond\nthird"


def test_border_color():
    style = Style(color=lambda value: f"<{value}>")
    component = Component(style=style)
    assert component._border_color("─") == "<─>"


def test_border_color_without_color():
    component = Component()
    assert component._border_color("─") == "─"


def test_wrap_lines():
    component = Component()
    lines = list(component._wrap_lines("hello world", width=5))
    assert [strip_ansi(line) for line in lines] == ["hello", "world"]


def test_wrap_lines_multiline():
    component = Component()
    lines = list(component._wrap_lines("hello\nworld", width=20))
    assert [strip_ansi(line) for line in lines] == ["hello", "world"]


def test_wrap_lines_dedents_text():
    component = Component()
    text = """
        hello
        world
    """
    lines = list(component._wrap_lines(text, width=20))
    assert [strip_ansi(line) for line in lines] == ["hello", "world"]


def test_wrap_lines_ignores_empty_lines():
    component = Component()
    lines = list(component._wrap_lines("hello\n\nworld", width=20))
    assert [strip_ansi(line) for line in lines] == ["hello", "world"]


def test_horizontal_line():
    component = Component()
    result = component._horizontal_line(
        left=component.border.top_left,
        right=component.border.top_right,
    )
    assert result.startswith(" " * component.margin.left)
    assert component.border.top_left in result
    assert component.border.top_right in result
    assert component.border.horizontal in result


def test_horizontal_line_uses_inner_width():
    layout = Layout(
        dimension=Dimension(width=20, height=10),
        margin=Margin(left=1, top=0, right=1, bottom=0),
    )
    component = Component(layout=layout)
    result = component._horizontal_line("L", "R")
    assert result == " L" + "─" * layout.inner_width + "R"


def test_add_row():
    component = Component()
    result = component.add_row("Hello")
    assert result.startswith(" " * component.margin.left)
    assert component.border.vertical in result
    assert "Hello" in result
    assert result.endswith(component.border.vertical)


def test_add_row_empty():
    component = Component()
    result = component.add_row()
    assert result.startswith(" " * component.margin.left)
    assert component.border.vertical in result
    assert result.endswith(component.border.vertical)


@pytest.mark.parametrize("align", ["left", "center", "right"])
def test_add_row_alignment(align):
    component = Component()
    result = component.add_row("Hello", align=align)
    assert "Hello" in result
    assert result.startswith(" " * component.margin.left)
    assert result.endswith(component.border.vertical)


def test_add_content_without_text():
    component = Component()
    assert list(component.add_content()) == []


@pytest.mark.parametrize("text", ["", None])
def test_add_content_with_empty_text(text):
    component = Component()
    assert list(component.add_content(text)) == []


def test_add_content():
    component = Component()
    result = list(component.add_content("Hello"))
    assert len(result) == 1
    assert "Hello" in result[0]


def test_add_content_with_alignment():
    component = Component()
    result = list(component.add_content("Hello", align="center"))
    assert len(result) == 1
    assert "Hello" in result[0]


def test_add_content_padded():
    component = Component()
    result = list(component.add_content("Hello", padded=True))
    assert len(result) == 2
    assert "Hello" not in result[0]
    assert "Hello" in result[1]


def test_add_content_wrap():
    layout = Layout(
        dimension=Dimension(width=15, height=10),
        margin=Margin(left=1, top=0, right=1, bottom=0),
        padding=Padding(left=1, top=0, right=1, bottom=0),
    )
    component = Component(layout=layout)
    result = list(component.add_content("hello world", wrap=True))
    assert len(result) == 2
    assert "hello" in result[0]
    assert "world" in result[1]


def test_add_content_multiline_with_wrap():
    layout = Layout(
        dimension=Dimension(width=20, height=10),
        margin=Margin(left=1, top=0, right=1, bottom=0),
        padding=Padding(left=1, top=0, right=1, bottom=0),
    )
    component = Component(layout=layout)
    result = list(component.add_content("hello\nworld", wrap=True))
    assert len(result) == 2
    assert "hello" in result[0]
    assert "world" in result[1]


def test_add_bottom_line():
    component = Component()
    result = list(component.add_bottom_line())
    assert len(result) == 1
    assert component.border.bottom_left in result[0]
    assert component.border.bottom_right in result[0]
    assert component.border.horizontal in result[0]


def test_add_top_line():
    component = Component()
    result = list(component.add_top_line())
    assert len(result) == 1
    assert component.border.top_left in result[0]
    assert component.border.top_right in result[0]
    assert component.border.horizontal in result[0]


def test_add_inner_line_enabled():
    component = Component()
    result = list(component.add_inner_line())
    assert len(result) == 1
    assert component.border.vertical_left in result[0]
    assert component.border.vertical_right in result[0]
    assert component.border.horizontal in result[0]


def test_add_inner_line_disabled():
    component = Component()
    assert list(component.add_inner_line(False)) == []


def test_add_margin_top():
    layout = Layout(margin=Margin(left=2, top=3, right=2, bottom=1))
    component = Component(layout=layout)
    result = list(component.add_margin_top())
    assert result == ["", "", ""]


def test_add_margin_bottom():
    layout = Layout(margin=Margin(left=2, top=1, right=2, bottom=3))
    component = Component(layout=layout)
    result = list(component.add_margin_bottom())
    assert result == ["", "", ""]


def test_add_padding_top():
    layout = Layout(padding=Padding(left=2, top=3, right=2, bottom=1))
    component = Component(layout=layout)
    result = list(component.add_padding_top())
    assert len(result) == 3
    assert all(component.border.vertical in row for row in result)


def test_add_padding_bottom():
    layout = Layout(padding=Padding(left=2, top=1, right=2, bottom=3))
    component = Component(layout=layout)
    result = list(component.add_padding_bottom())
    assert len(result) == 3
    assert all(component.border.vertical in row for row in result)


def test_add_row_aligns_ansi_text_by_visible_width():
    component = Component()
    text = "\x1b[35mHello\x1b[0m"
    row = component.add_row(text, align="center")
    visible = strip_ansi(row)
    assert "Hello" in visible
    assert len(visible) == (component.margin.left + component.layout.border_width)


def test_ornate_content_renders_text():
    component = Component()
    result = component._ornate_content("Hello", "╞", "╡")
    visible = strip_ansi(result)
    assert "Hello" in visible
    assert visible.startswith("  ╞")
    assert visible.endswith("╡")


def test_ornate_content_aligns_text_center():
    component = Component()
    result = component._ornate_content("Hello", "╞", "╡", align="center")
    visible = strip_ansi(result)
    left = visible.index("╞") + 1
    right = visible.rindex("╡")
    content = visible[left:right]
    text_position = content.index("Hello")
    left_padding = text_position
    right_padding = len(content) - text_position - len("Hello")
    assert abs(left_padding - right_padding) <= 1


def test_ornate_content_aligns_text_right():
    component = Component()
    result = component._ornate_content("Hello", "╞", "╡", align="right")
    visible = strip_ansi(result)
    assert visible.rstrip().endswith("Hello ╡")


def test_ornate_content_aligns_text_left():
    component = Component()
    result = component._ornate_content("Hello", "╞", "╡", align="left")
    visible = strip_ansi(result)
    assert "╞ Hello" in visible


def test_ornate_content_aligns_ansi_text_by_visible_width():
    component = Component()
    plain = component._ornate_content("Hello", "╞", "╡", align="center")
    colored = component._ornate_content(
        "\x1b[35mHello\x1b[0m", "╞", "╡", align="center"
    )
    assert len(strip_ansi(colored)) == len(strip_ansi(plain))


def test_ornate_width_accounts_for_ansi_sequences():
    component = Component()
    plain = component._ornate_width("╞", "╡", offset=0)
    colored = component._ornate_width("\x1b[31m╞\x1b[0m", "\x1b[31m╡\x1b[0m", offset=0)
    assert colored < plain


def test_ornate_content_has_expected_width():
    component = Component()
    result = component._ornate_content("Hello", "╞", "╡")
    visible = strip_ansi(result)
    assert len(visible) == (
        component.margin.left
        + component.layout.border_width
        - ORNATE_CONTENT_OFFSET
        - ORNATE_CONTENT_SPACING
        + 4
    )


def test_ornate_horizontal_line_renders_ornaments():
    component = Component()
    result = component._ornate_horizontal_line("╔", "╞", "╡", "╗")
    visible = strip_ansi(result)
    assert "╔" in visible
    assert "╞" in visible
    assert "╡" in visible
    assert "╗" in visible


def test_ornate_horizontal_line_has_expected_width():
    component = Component()
    result = component._ornate_horizontal_line("╔", "╞", "╡", "╗")
    visible = strip_ansi(result)
    assert len(visible) == (
        component.margin.left
        + component.layout.border_width
        - ORNATE_CONTENT_OFFSET
        + 6
    )


def test_ornate_empty_line_renders_ornaments():
    component = Component()
    result = component._ornate_empty_line("╞", "╡")
    visible = strip_ansi(result)
    assert visible.startswith("  ╞")
    assert visible.endswith("╡")


def test_ornate_empty_line_has_expected_width():
    component = Component()
    result = component._ornate_empty_line("╞", "╡")
    visible = strip_ansi(result)
    assert len(visible) == (
        component.margin.left
        + component.layout.border_width
        - ORNATE_EMPTY_LINE_OFFSET
        + 2
    )


def test_ornate_empty_line_colored_ornaments_account_for_ansi():
    component = Component()
    left = "\x1b[31m╞\x1b[0m"
    right = "\x1b[31m╡\x1b[0m"
    result = component._ornate_empty_line(left, right)
    visible = strip_ansi(result)
    expected = (
        component.margin.left
        + component.layout.border_width
        - ORNATE_EMPTY_LINE_OFFSET
        - ansi_length(left)
        - ansi_length(right)
        + 2
    )
    assert len(visible) == expected


def test_ornate_width_rejects_negative_available_width():
    component = Component()
    with pytest.raises(ValueError, match="ornaments are wider"):
        component._ornate_width(
            "left", "right", offset=component.layout.border_width + 1
        )
