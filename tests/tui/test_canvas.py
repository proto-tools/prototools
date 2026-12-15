from prototools.tui.canvas import Canvas, Drawable
from prototools.tui.cards import TextCard
from prototools.tui.models import Figure, Rectangle


def test_canvas_dimensions_str_and_clear(capsys):
    canvas = Canvas(width=5, height=3, bg="..")
    assert str(canvas) == "5x3"
    assert canvas._canvas[0] == ["..", "..", "..", "..", ".."]
    canvas.set_dimensions(4, 2, space=1)
    assert str(canvas) == "4x2"
    assert canvas.bg == " "
    assert canvas._canvas == [[" ", " ", " ", " "], [" ", " ", " ", " "]]
    canvas.write_at(0, 0, "XY")
    assert canvas._canvas[0][0] == "XY"
    canvas.clear_canvas()
    assert canvas._canvas[0][0] == " "
    canvas.show()
    out = capsys.readouterr().out
    assert out == "    \n    \n"


def test_canvas_draw_at_clips_out_of_bounds():
    canvas = Canvas(width=3, height=2)
    canvas._draw_at(-2, 0, "ABCD")
    canvas._draw_at(0, -1, "ABCD")
    canvas._draw_at(0, 5, "ABCD")
    assert canvas._canvas == [["  ", "  ", "  "], ["  ", "  ", "  "]]


def test_canvas_draw_figure_and_drawable_protocol():
    canvas = Canvas(width=8, height=6)
    rect = Rectangle(x=1, y=1, width=2, height=2, color=lambda s: f"*{s}")
    assert isinstance(rect, Figure)
    canvas.draw_figure(rect, char="#")
    assert canvas._canvas[1][1] == "*#"
    tcard = TextCard(x=0, y=0, text="OK")
    assert isinstance(tcard, Drawable)
    canvas.draw(tcard)
    assert "OK" in "".join(canvas._canvas[1])
