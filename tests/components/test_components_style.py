import pytest

from prototools.components.style import Border, Style


def test_border_default():
    border = Border()
    assert border.type == "light"
    assert border.top_left == "┌"
    assert border.top_right == "┐"
    assert border.bottom_left == "└"
    assert border.bottom_right == "┘"
    assert border.vertical == "│"
    assert border.vertical_left == "├"
    assert border.vertical_right == "┤"
    assert border.horizontal == "─"
    assert border.horizontal_top == "┬"
    assert border.horizontal_bottom == "┴"
    assert border.intersection == "┼"


@pytest.mark.parametrize(
    ("border_type", "top_left", "horizontal", "vertical"),
    [
        ("ascii", "+", "-", "|"),
        ("borderless", " ", " ", " "),
        ("dot", "⋅", "⋅", "⋅"),
        ("double", "╔", "═", "║"),
        ("heavy", "┏", "━", "┃"),
        ("light", "┌", "─", "│"),
        ("rounded", "╭", "─", "│"),
    ],
)
def test_border_set_style(border_type, top_left, horizontal, vertical):
    border = Border()
    border.set_style(border_type)
    assert border.type == border_type
    assert border.top_left == top_left
    assert border.horizontal == horizontal
    assert border.vertical == vertical


@pytest.mark.parametrize("border_type", ["invalid", "", "LIGHT", "DOT", "unknown"])
def test_border_set_style_rejects_invalid_type(border_type):
    border = Border()
    with pytest.raises(ValueError, match="invalid border type"):
        border.set_style(border_type)


def test_border_rejects_invalid_type_on_creation():
    with pytest.raises(ValueError, match="invalid border type"):
        Border("invalid")


def test_border_set_style_updates_all_characters():
    border = Border()
    border.set_style("ascii")
    assert border.top_left == "+"
    assert border.top_right == "+"
    assert border.bottom_left == "+"
    assert border.bottom_right == "+"
    assert border.vertical == "|"
    assert border.vertical_left == "+"
    assert border.vertical_right == "+"
    assert border.horizontal == "-"
    assert border.horizontal_top == "+"
    assert border.horizontal_bottom == "+"
    assert border.intersection == "+"


def test_border_dot_sets_all_characters():
    border = Border("dot")
    assert border.type == "dot"
    assert border.top_left == "⋅"
    assert border.top_right == "⋅"
    assert border.bottom_left == "⋅"
    assert border.bottom_right == "⋅"
    assert border.vertical == "⋅"
    assert border.vertical_left == "⋅"
    assert border.vertical_right == "⋅"
    assert border.horizontal == "⋅"
    assert border.horizontal_top == "⋅"
    assert border.horizontal_bottom == "⋅"
    assert border.intersection == "⋅"


def test_border_can_change_style_multiple_times():
    border = Border()
    border.set_style("ascii")
    assert border.type == "ascii"
    assert border.horizontal == "-"
    border.set_style("dot")
    assert border.type == "dot"
    assert border.horizontal == "⋅"
    border.set_style("double")
    assert border.type == "double"
    assert border.horizontal == "═"
    border.set_style("rounded")
    assert border.type == "rounded"
    assert border.top_left == "╭"


def test_style_defaults():
    style = Style()
    assert isinstance(style.border, Border)
    assert style.border.type == "light"
    assert style.color is None


def test_style_accepts_border():
    border = Border("ascii")
    style = Style(border=border)
    assert style.border is border


def test_style_accepts_color():
    color = lambda value: f"<{value}>"
    style = Style(color=color)
    assert style.color is color


def test_style_set_border():
    style = Style()
    style.set_border("ascii")
    assert style.border.type == "ascii"
    assert style.border.horizontal == "-"
    assert style.border.vertical == "|"


def test_style_set_border_defaults_to_light():
    style = Style()
    style.set_border("ascii")
    style.set_border()
    assert style.border.type == "light"


def test_style_set_color_none():
    style = Style(color=lambda value: value)
    style.set_color(None)
    assert style.color is None


def test_style_set_color_callable():
    style = Style()
    color = lambda value: f"<{value}>"
    style.set_color(color)
    assert style.color is color
    assert style.apply_color("text") == "<text>"


def test_style_set_color_string():
    style = Style()
    style.set_color("red")
    assert callable(style.color)
    assert style.color is not None
    assert style.color("text") != "text"


def test_style_set_color_invalid_string():
    style = Style()
    style.set_color("invalid")
    with pytest.raises(ValueError, match="Invalid foreground color"):
        style.apply_color("text")


@pytest.mark.parametrize("color", [123, 1.5, [], {}, object()])
def test_style_set_color_rejects_invalid_type(color):
    style = Style()
    with pytest.raises(TypeError, match="color must be a string, callable, or None"):
        style.set_color(color)


def test_style_apply_color_without_color():
    style = Style()
    assert style.apply_color("text") == "text"


def test_style_apply_color_with_callable():
    style = Style()
    style.set_color(lambda value: f"<{value}>")
    assert style.apply_color("text") == "<text>"


def test_style_copy():
    border = Border("ascii")
    color = lambda value: f"<{value}>"
    style = Style(border=border, color=color)
    copied = style.copy()
    assert copied == style
    assert copied is not style
    assert copied.border is not style.border
    assert copied.border.type == style.border.type
    assert copied.color is style.color


def test_style_copy_is_independent():
    style = Style(border=Border("ascii"))
    copied = style.copy()
    copied.set_border("double")
    assert style.border.type == "ascii"
    assert copied.border.type == "double"


def test_border_copy_is_not_shared_by_style_copy():
    style = Style(border=Border("rounded"))
    copied = style.copy()
    copied.border.set_style("heavy")
    assert style.border.type == "rounded"
    assert copied.border.type == "heavy"
