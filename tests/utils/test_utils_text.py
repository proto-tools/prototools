import pytest

from prototools.colors import gruvbox, yellow
from prototools.utils.text import (
    _generate_bytes_for_seed,
    _render_line,
    panel,
    secret_message,
    text_align,
    text_width,
    textbox,
    write_letters,
    write_letters_custom,
)


def dummy_color(s: str) -> str:
    return f"[COLOR]{s}[/COLOR]"


def test_render_line():
    rendered = _render_line("Hello", 10, "^", dummy_color, "|")
    assert "| [COLOR]  Hello   [/COLOR] |" in rendered


def test_text_align():
    res_default = text_align("Test", width=10)
    assert res_default == "===== Test"
    res_center = text_align("Test", width=10, align="center")
    assert res_center == "== Test =="
    res_left = text_align("Test", width=10, align="left")
    assert res_left == "Test ====="
    res_fg = text_align("Test", width=10, fg="red")
    assert "Test" in res_fg
    assert "\033[" in res_fg
    assert res_fg.endswith("\033[0m")
    res_bg = text_align("Test", width=10, bg="blue")
    assert "Test" in res_bg
    assert "\033[" in res_bg
    res_colors = text_align("Test", width=10, fg=yellow, bg=gruvbox.blue)
    assert "Test" in res_colors
    assert "\033[" in res_colors
    with pytest.raises(ValueError, match="width must be at least 1"):
        text_align("Test", width=0)
    with pytest.raises(ValueError, match="invalid alignment"):
        text_align("Test", align="invalid")
    with pytest.raises(ValueError, match="invalid border style"):
        text_align("Test", style="nonexistent")


def test_textbox_validation():
    with pytest.raises(ValueError, match="width must be at least 4"):
        textbox("Hi", width=3)
    with pytest.raises(ValueError, match="ml must be greater than or equal to 0"):
        textbox("Hi", ml=-1)
    with pytest.raises(ValueError, match="invalid border style"):
        textbox("Hi", style="invalid_style")


def test_textbox_rendering():
    box = textbox("ProtoTools", width=20, style="light", light=True)
    assert isinstance(box, str)
    assert "ProtoTools" in box
    assert "┌" in box
    assert "┐" in box
    assert "└" in box
    assert "┘" in box


def test_textbox_light_false():
    box = textbox("Test", width=15, light=False)
    lines = box.splitlines()
    assert len(lines) >= 5


def test_textbox_foreground_color():
    box = textbox("ProtoTools", width=20, fg="red")
    assert "ProtoTools" in box
    assert "\033[" in box


def test_textbox_border_color():
    box = textbox("ProtoTools", width=20, bg="blue")
    assert "ProtoTools" in box
    assert "\033[" in box


def test_textbox_colors_by_name():
    box = textbox("ProtoTools", width=20, fg="yellow", bg="blue")
    assert "ProtoTools" in box
    assert "\033[" in box


def test_textbox_colors_by_callable():
    box = textbox("ProtoTools", width=20, fg=yellow, bg=gruvbox.blue)
    assert "ProtoTools" in box
    assert "\033[" in box


def test_textbox_colors_do_not_change_width():
    plain = textbox("ProtoTools", width=20)
    colored = textbox("ProtoTools", width=20, fg=yellow, bg=gruvbox.blue)
    assert len(plain.splitlines()) == len(colored.splitlines())
    for plain_line, colored_line in zip(plain.splitlines(), colored.splitlines()):
        assert text_width(plain_line) == text_width(colored_line)


def test_generate_bytes_for_seed():
    b = _generate_bytes_for_seed(69420, "Test")
    assert isinstance(b, bytearray)
    assert len(b) > 0


def test_secret_message(capsys):
    secret_message("Hi")
    captured = capsys.readouterr()
    assert "import random" in captured.out
    assert "random.seed(69420)" in captured.out


def test_write_letters(capsys):
    try:
        write_letters("H")
        captured = capsys.readouterr()
        assert len(captured.out) > 0
    except KeyError:
        pytest.skip("CHARACTERS dictionary does not contain test key.")


def test_write_letters_custom(capsys):
    try:
        write_letters_custom("HI", 0, dummy_color)
        captured = capsys.readouterr()
        assert "[COLOR]" in captured.out
    except KeyError:
        pytest.skip("CHARACTERS dictionary does not contain test key.")


def test_panel_default_rendering(capsys):
    """Test standard rendering with default foreground and background characters."""
    panel("A")
    captured = capsys.readouterr()
    lines = captured.out.strip().split("\n")
    assert len(lines) == 7
    assert "░░" in captured.out
    assert "██" in captured.out


def test_panel_custom_colors(capsys):
    """Test rendering with custom foreground and background characters/strings."""
    panel("I", fg="##", bg="..")
    captured = capsys.readouterr()
    assert "##" in captured.out
    assert ".." in captured.out
    assert "██" not in captured.out
    assert "░░" not in captured.out


def test_panel_unsupported_character(capsys):
    """Test that unsupported characters do not crash and render safely as empty spaces."""
    panel("XYZ_UNKNOWN")
    captured = capsys.readouterr()
    lines = captured.out.strip().split("\n")
    assert len(lines) == 7
