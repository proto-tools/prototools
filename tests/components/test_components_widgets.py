from unittest.mock import Mock

from prototools.components.widgets import Box, Footer, Header, Items, Prompt, Text
from prototools.menu.items import Item


def test_box_defaults():
    box = Box()
    assert box.title is None
    assert box.title_align == "center"
    assert box.subtitle is None
    assert box.subtitle_align == "left"
    assert box.text is None
    assert box.text_align == "left"


def test_box_renders_content():
    box = Box(title="Prototools", subtitle="A subtitle", text="Some text")
    output = box.to_str()
    assert "Prototools" in output
    assert "A subtitle" in output
    assert "Some text" in output


def test_header_defaults():
    header = Header()
    assert header.title is None
    assert header.title_align == "center"
    assert header.subtitle is None
    assert header.subtitle_align == "center"
    assert header.show_bottom is True


def test_header_renders_content():
    header = Header(title="Prototools", subtitle="A subtitle")
    output = header.to_str()
    assert "Prototools" in output
    assert "A subtitle" in output


def test_header_can_hide_bottom_line():
    header = Header(title="Prototools", show_bottom=False)
    assert "Prototools" in header.to_str()


def test_text_defaults():
    text = Text()
    assert text.text is None
    assert text.text_align == "left"
    assert text.show_top is False
    assert text.show_bottom is False


def test_text_renders_content():
    text = Text(text="Hello world")
    assert "Hello world" in text.to_str()


def test_text_can_show_top_and_bottom_lines():
    text = Text(text="Hello", show_top=True, show_bottom=True)
    assert "Hello" in text.to_str()


def test_items_defaults():
    items = Items()
    assert items.items == []
    assert items.current_index == 0
    assert items.align == "left"
    assert items.marker == ">"
    assert items.color_select is None


def test_items_renders_items():
    items = Items(items=[Item("Accounts"), Item("Transactions")])
    output = items.to_str()
    assert "Accounts" in output
    assert "Transactions" in output


def test_items_marks_current_item():
    items = Items(items=[Item("Accounts"), Item("Transactions")], current_index=1)
    output = items.to_str()
    assert "> Transactions" in output
    assert "> Accounts" not in output


def test_items_uses_custom_marker():
    items = Items(items=[Item("Accounts")], marker="*")
    assert "* Accounts" in items.to_str()


def test_items_applies_color_to_selected_item():
    color_select = Mock(side_effect=lambda text: f"[{text}]")
    items = Items(
        items=[Item("Accounts"), Item("Transactions")],
        current_index=1,
        color_select=color_select,
    )
    output = items.to_str()
    color_select.assert_called_once_with("> Transactions")
    assert "[> Transactions]" in output


def test_items_does_not_apply_color_to_unselected_items():
    color_select = Mock(side_effect=lambda text: f"[{text}]")
    items = Items(
        items=[Item("Accounts"), Item("Transactions")],
        current_index=0,
        color_select=color_select,
    )
    items.to_str()
    color_select.assert_called_once_with("> Accounts")


def test_items_with_empty_sequence():
    items = Items()
    assert "1 -" not in items.to_str()


def test_items_can_show_numbers():
    items = Items(items=[Item("Accounts"), Item("Transactions")], show_numbers=True)
    output = items.to_str()
    assert "1 - Accounts" in output
    assert "2 - Transactions" in output


def test_footer_defaults():
    footer = Footer()
    assert footer.text is None
    assert footer.text_align == "right"
    assert footer.show_top is False


def test_footer_renders_content():
    footer = Footer(text="Goodbye")
    assert "Goodbye" in footer.to_str()


def test_footer_can_show_top_line():
    footer = Footer(text="Footer", show_top=True)
    assert "Footer" in footer.to_str()


def test_prompt_defaults():
    prompt = Prompt()
    assert prompt.prompt == "> "


def test_prompt_accepts_custom_prompt():
    prompt = Prompt(prompt=">>> ")
    assert prompt.prompt == ">>> "


def test_prompt_renders_prompt():
    prompt = Prompt()
    assert "> " in prompt.to_str()


def test_prompt_renders_custom_prompt():
    prompt = Prompt(prompt="Enter value: ")
    assert "Enter value: " in prompt.to_str()
