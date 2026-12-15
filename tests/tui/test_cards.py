from prototools.components.style import Border, Style
from prototools.tui.canvas import Canvas
from prototools.tui.cards import Card, ListCard, TextCard, UmlCard


def _bracket(text: str) -> str:
    return f"<{text}>"


def test_card_style_resolution_and_rendering():
    canvas = Canvas(width=10, height=6)
    card = Card(x=1, y=1, width=5, height=4, rounded=True, color=_bracket)
    resolved = card.resolve_style()
    assert resolved.border.type == "rounded"
    assert resolved.color is _bracket
    card.draw(canvas)
    lines = ["".join(row) for row in canvas._generate()]
    assert "<╭" in lines[1]
    assert "<─" in lines[1]
    assert "<╰" in lines[4]
    empty_canvas = Canvas(width=6, height=4)
    Card(x=0, y=0, width=1, height=3).draw(empty_canvas)
    assert all(cell == "  " for row in empty_canvas._generate() for cell in row)


def test_card_explicit_border_and_base_style_copy():
    base_style = Style(border=Border("ascii"))
    card = Card(x=0, y=0, width=4, height=3, border="double", style=base_style)
    resolved = card.resolve_style()
    assert resolved.border.type == "double"
    assert base_style.border.type == "ascii"


def test_text_card_renders_text_inside_border():
    canvas = Canvas(width=14, height=5)
    tcard = TextCard(x=1, y=1, text="Hola", rounded=False)
    assert tcard.height == 3
    assert tcard.width >= 3
    tcard.draw(canvas)
    row_text = "".join(canvas._canvas[2])
    assert "Ho" in row_text
    assert "la" in row_text


def test_list_card_renders_all_items():
    items = ["uno", "dos", "tres"]
    canvas = Canvas(width=14, height=7)
    lcard = ListCard(x=1, y=1, items=items, border="light")
    assert lcard.height == len(items) + 2
    lcard.draw(canvas)
    rendered = "\n".join("".join(row) for row in canvas._generate())
    assert "un" in rendered
    assert "do" in rendered
    assert "tr" in rendered


def test_uml_card_renders_name_attributes_and_methods():
    canvas = Canvas(width=18, height=10)
    uml = UmlCard(
        x=1, y=1, name="User", attributes=["id", "name"], methods=["save()", "delete()"]
    )
    assert uml.height == 2 + 2 + 5
    uml.draw(canvas)
    rendered = "\n".join("".join(row) for row in canvas._generate())
    assert "Us" in rendered
    assert "id" in rendered
    assert "sa" in rendered
