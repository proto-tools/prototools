import pytest

from prototools.utils.format import (
    ansi_length,
    get_align_char,
    strip_ansi,
    strip_string,
    text_width,
    wrap_text,
)


def dummy_color(s: str) -> str:
    return f"[COLOR]{s}[/COLOR]"


def test_strip_ansi():
    assert strip_ansi("\x1b[31mHello\x1b[0m World") == "Hello World"
    assert strip_ansi("Plain text") == "Plain text"
    assert strip_ansi("") == ""


def test_ansi_length():
    assert ansi_length("\x1b[31mHello\x1b[0m") == 9
    assert ansi_length("Hello") == 0


def test_text_width():
    assert text_width("\x1b[31mHello\x1b[0m World") == 11
    assert text_width("Test") == 4


def test_strip_string():
    assert strip_string("  hello  ", None) == "hello"
    assert strip_string("---hello---", "-") == "hello"
    assert strip_string("  hello  ", False) == "  hello  "
    assert strip_string("abc", "c") == "ab"


def test_wrap_text_basic():
    text = "Hello World"
    wrapped = wrap_text(text, width=5)
    assert wrapped == ["Hello\x1b[0m", "World\x1b[0m"]


def test_wrap_text_invalid_width():
    with pytest.raises(ValueError, match="width must be at least 1"):
        wrap_text("Test", width=0)


def test_wrap_text_empty_lines():
    assert wrap_text("", width=5) == []


def test_get_align_char():
    assert get_align_char("left") == "<"
    assert get_align_char("center") == "^"
    assert get_align_char("right") == ">"
    with pytest.raises(ValueError, match="invalid alignment"):
        get_align_char("unknown")


def test_wrap_text_preserves_ansi_across_lines():
    cyan = "\x1b[36m"
    reset = "\x1b[0m"
    text = f"{cyan}hello\nworld{reset}"
    result = wrap_text(text, width=20)
    assert len(result) == 2
    assert "hello" in result[0]
    assert "world" in result[1]
    assert result[0].startswith(cyan)
    assert result[1].startswith(cyan)
