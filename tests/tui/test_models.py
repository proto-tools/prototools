import pytest

from prototools.tui.models import (
    Circle,
    Figure,
    Rectangle,
    Triangle,
    default_colorizer,
    max_item_length,
)


def test_default_colorizer_and_max_item_length():
    assert default_colorizer("abc") == "abc"
    assert max_item_length([]) == 0
    assert max_item_length([], fallback=7) == 7
    assert max_item_length(["a", "longer_item", 1234]) == len("longer_item")


def test_figure_base_move_color_and_not_implemented():
    fig = Figure(x=2, y=3)
    assert (fig.x, fig.y) == (2, 3)
    assert fig.color is None
    fig.move(4, -1)
    assert (fig.x, fig.y) == (6, 2)

    def _wrap(s: str) -> str:
        return f"[{s}]"

    fig.change_color(_wrap)
    assert fig.color is _wrap
    with pytest.raises(NotImplementedError):
        fig.get_pos()


def test_rectangle_positions_and_degenerate_sizes():
    rect = Rectangle(x=1, y=2, width=3, height=3)
    positions = rect.get_pos()
    assert len(positions) == len(set(positions))
    assert (1, 2) in positions
    assert (3, 2) in positions
    assert (1, 4) in positions
    assert (3, 4) in positions
    assert (2, 3) not in positions
    assert Rectangle(x=0, y=0, width=0, height=3).get_pos() == []
    assert Rectangle(x=0, y=0, width=3, height=-1).get_pos() == []


def test_triangle_positions_and_degenerate_size():
    tri = Triangle(x=0, y=0, side=3)
    positions = tri.get_pos()
    assert len(positions) > 0
    base_points = [(col, 2) for col in range(5)]
    for pt in base_points:
        assert pt in positions
    assert Triangle(x=0, y=0, side=0).get_pos() == []


def test_circle_positions_and_negative_radius():
    circle = Circle(x=0, y=0, r=2)
    positions = circle.get_pos()
    assert len(positions) > 0
    assert (2, 0) in positions
    assert Circle(x=0, y=0, r=-1).get_pos() == []
