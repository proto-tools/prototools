import pytest

from prototools.components.layout import Dimension, Layout, Margin, Padding


def test_margin_default():
    margin = Margin.default()
    assert margin.left == 2
    assert margin.top == 1
    assert margin.right == 2
    assert margin.bottom == 1


def test_padding_default():
    padding = Padding.default()
    assert padding.left == 2
    assert padding.top == 1
    assert padding.right == 2
    assert padding.bottom == 1


def test_insets_horizontal():
    margin = Margin(left=2, top=1, right=3, bottom=4)
    assert margin.horizontal == 5


def test_insets_vertical():
    margin = Margin(left=2, top=1, right=3, bottom=4)
    assert margin.vertical == 5


def test_margin_copy():
    margin = Margin(left=2, top=1, right=3, bottom=4)
    copied = margin.copy()
    assert copied == margin
    assert copied is not margin
    assert type(copied) is Margin


def test_padding_copy():
    padding = Padding(left=2, top=1, right=3, bottom=4)
    copied = padding.copy()
    assert copied == padding
    assert copied is not padding
    assert type(copied) is Padding


def test_dimension_defaults():
    dimension = Dimension()
    assert dimension.width == 80
    assert dimension.height == 40


def test_dimension_custom_values():
    dimension = Dimension(width=40, height=20)
    assert dimension.width == 40
    assert dimension.height == 20


def test_dimension_from_dimension():
    dimension = Dimension(width=40, height=20)
    copied = Dimension.from_dimension(dimension)
    assert copied == dimension
    assert copied is not dimension


def test_dimension_from_dimension_is_independent():
    dimension = Dimension(width=40, height=20)
    copied = Dimension.from_dimension(dimension)
    copied.width = 100
    assert dimension.width == 40
    assert copied.width == 100


def test_dimension_str():
    dimension = Dimension(width=40, height=20)
    assert str(dimension) == "40x20"


def test_dimension_copy():
    dimension = Dimension(width=40, height=20)
    copied = dimension.copy()
    assert copied == dimension
    assert copied is not dimension


def test_dimension_copy_is_independent():
    dimension = Dimension(width=40, height=20)
    copied = dimension.copy()
    copied.width = 100
    assert dimension.width == 40
    assert copied.width == 100


def test_layout_defaults():
    layout = Layout()
    assert isinstance(layout.dimension, Dimension)
    assert isinstance(layout.margin, Margin)
    assert isinstance(layout.padding, Padding)
    assert layout.dimension == Dimension()
    assert layout.margin == Margin.default()
    assert layout.padding == Padding.default()


def test_layout_custom_values():
    dimension = Dimension(width=100, height=50)
    margin = Margin(left=1, top=2, right=3, bottom=4)
    padding = Padding(left=5, top=6, right=7, bottom=8)
    layout = Layout(dimension=dimension, margin=margin, padding=padding)
    assert layout.dimension is dimension
    assert layout.margin is margin
    assert layout.padding is padding


def test_layout_outer_width():
    layout = Layout(
        dimension=Dimension(width=100, height=40),
        margin=Margin(left=2, top=1, right=3, bottom=1),
    )
    assert layout.outer_width == 94


def test_layout_border_width():
    layout = Layout(
        dimension=Dimension(width=100, height=40),
        margin=Margin(left=2, top=1, right=3, bottom=1),
    )
    assert layout.border_width == 94
    assert layout.border_width == layout.outer_width


def test_layout_inner_width():
    layout = Layout(
        dimension=Dimension(width=100, height=40),
        margin=Margin(left=2, top=1, right=3, bottom=1),
    )
    assert layout.inner_width == 92


def test_layout_content_width():
    layout = Layout(
        dimension=Dimension(width=100, height=40),
        margin=Margin(left=2, top=1, right=3, bottom=1),
        padding=Padding(left=4, top=1, right=5, bottom=1),
    )
    assert layout.content_width == 83


def test_layout_copy():
    layout = Layout(
        dimension=Dimension(width=100, height=50),
        margin=Margin(left=1, top=2, right=3, bottom=4),
        padding=Padding(left=5, top=6, right=7, bottom=8),
    )
    copied = layout.copy()
    assert copied == layout
    assert copied is not layout
    assert copied.dimension is not layout.dimension
    assert copied.margin is not layout.margin
    assert copied.padding is not layout.padding


def test_layout_copy_is_independent():
    layout = Layout(
        dimension=Dimension(width=100, height=50),
        margin=Margin(left=1, top=2, right=3, bottom=4),
        padding=Padding(left=5, top=6, right=7, bottom=8),
    )
    copied = layout.copy()
    copied.dimension.width = 200
    copied.margin.left = 10
    copied.padding.left = 20
    assert layout.dimension.width == 100
    assert layout.margin.left == 1
    assert layout.padding.left == 5


def test_insets_from_spec_single_int():
    margin = Margin.from_spec(3)
    assert margin.top == 3
    assert margin.right == 3
    assert margin.bottom == 3
    assert margin.left == 3


def test_insets_from_spec_single_value_sequence():
    padding = Padding.from_spec([2])
    assert padding.top == 2
    assert padding.right == 2
    assert padding.bottom == 2
    assert padding.left == 2


def test_insets_from_spec_two_values():
    margin = Margin.from_spec((1, 4))
    assert margin.top == 1
    assert margin.right == 4
    assert margin.bottom == 1
    assert margin.left == 4


def test_insets_from_spec_four_values():
    padding = Padding.from_spec([1, 2, 3, 4])
    assert padding.top == 1
    assert padding.right == 2
    assert padding.bottom == 3
    assert padding.left == 4


def test_insets_from_spec_invalid_length():
    with pytest.raises(ValueError):
        Margin.from_spec((1, 2, 3))


def test_insets_from_spec_invalid_type():
    with pytest.raises(TypeError):
        Margin.from_spec("invalid")  # type: ignore[arg-type]


def test_layout_set_margin():
    layout = Layout()
    layout.set_margin((2, 5))
    assert layout.margin.top == 2
    assert layout.margin.bottom == 2
    assert layout.margin.left == 5
    assert layout.margin.right == 5


def test_layout_set_padding():
    layout = Layout()
    layout.set_padding(3)
    assert layout.padding.top == 3
    assert layout.padding.right == 3
    assert layout.padding.bottom == 3
    assert layout.padding.left == 3
