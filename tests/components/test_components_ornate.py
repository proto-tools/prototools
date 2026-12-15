import pytest

from prototools.colors import create_color as cc
from prototools.colors import red
from prototools.components.layout import Dimension, Layout, Margin, Padding
from prototools.components.ornate import OrnateBox
from prototools.components.style import Border, Style
from prototools.utils.format import strip_ansi, text_width


def test_ornate_box_defaults():
    box = OrnateBox()
    assert box.title == ""
    assert box.title_align == "center"
    assert box.text is None
    assert box.text_align == "left"
    assert box.footer == ""
    assert box.footer_align == "right"
    assert isinstance(box.layout, Layout)
    assert isinstance(box.style, Style)


def test_ornate_box_generate_yields_consistent_visible_widths():
    box = OrnateBox(
        title="Box-drawing characters",
        text="Semigraphics widely used in text user interfaces to draw various frames.",
        footer="source: Wikipedia",
        title_align="center",
        text_align="left",
        footer_align="right",
    )
    lines = list(box.generate())
    non_empty = [line for line in lines if text_width(line) > 0]
    assert len(non_empty) >= 6
    widths = {text_width(line) for line in non_empty}
    assert len(widths) == 1


def test_ornate_box_to_str_matches_joined_generate():
    box = OrnateBox(title="Header", text="Body content", footer="Footer")
    assert box.to_str() == "\n".join(box.generate())


def test_ornate_box_omits_text_rows_when_text_is_none():
    layout = Layout(
        dimension=Dimension(width=40, height=10),
        margin=Margin(top=0, bottom=0, left=0, right=0),
        padding=Padding(top=0, bottom=0, left=1, right=1),
    )
    without_text = OrnateBox(layout=layout, title="T", footer="F", text=None)
    with_empty_text = OrnateBox(layout=layout, title="T", footer="F", text="")
    assert list(without_text.generate()) == list(with_empty_text.generate())


@pytest.mark.parametrize("align", ["left", "center", "right"])
def test_ornate_box_alignments_for_title_text_and_footer(align):
    box = OrnateBox(
        title="Title",
        title_align=align,
        text="Sample body line",
        text_align=align,
        footer="Footer",
        footer_align=align,
    )
    lines = list(box.generate())
    stripped_non_empty = [strip_ansi(line) for line in lines if text_width(line) > 0]
    expected_width = len(stripped_non_empty[0])
    assert all(len(line) == expected_width for line in stripped_non_empty)


@pytest.mark.parametrize(
    "border_type", ["light", "ascii", "dot", "double", "heavy", "rounded"]
)
def test_ornate_box_supports_border_styles(border_type):
    style = Style(border=Border(border_type))
    box = OrnateBox(style=style, title="Title", text="Body text", footer="Footer")
    lines = list(box.generate())
    non_empty = [line for line in lines if text_width(line) > 0]
    widths = {text_width(line) for line in non_empty}
    assert len(widths) == 1


def test_ornate_box_applies_margins_and_padding():
    layout = Layout(
        dimension=Dimension(width=40, height=12),
        margin=Margin(top=1, bottom=2, left=2, right=0),
        padding=Padding(top=1, bottom=1, left=2, right=2),
    )
    box = OrnateBox(
        layout=layout, title="Title", text="Wrapped body text", footer="End"
    )
    lines = list(box.generate())
    assert lines[0] == ""
    assert lines[-2:] == ["", ""]
    non_empty = [line for line in lines if line != ""]
    assert all(line.startswith("  ") for line in non_empty)
    assert len({text_width(line) for line in non_empty}) == 1


def test_ornate_box_preserves_width_with_ansi_and_truecolor_text():
    colored_text = (
        f"{red('Error alert')} and {cc(fg='#fb4934')('highlighted token')} in body"
    )
    box = OrnateBox(title="Colored Content", text=colored_text, footer="Status: OK")
    lines = list(box.generate())
    non_empty = [line for line in lines if text_width(line) > 0]
    widths = {text_width(line) for line in non_empty}
    assert len(widths) == 1


def test_ornate_box_raises_when_ornaments_exceed_width():
    narrow_layout = Layout(dimension=Dimension(width=2, height=6))
    box = OrnateBox(layout=narrow_layout, title="Title", text="Text", footer="Footer")
    with pytest.raises(
        ValueError, match="ornaments are wider than the available component width"
    ):
        list(box.generate())
