import pytest

from prototools.colors import blue, create_color, green, red
from prototools.colors.colorize import _colorize, _hex_to_rgb


def test_colorize_reset_shortcut() -> None:
    result = _colorize("", ("reset",))
    assert result == "\x1b[0m"


def test_colorize_foreground() -> None:
    result = _colorize("hello", fg="red")
    assert result == "\x1b[31mhello\x1b[0m"


def test_colorize_background() -> None:
    result = _colorize("hello", opts=("norest",), bg="green")
    assert result == "\x1b[42mhello"


def test_colorize_options() -> None:
    result = _colorize("bold text", opts=("bold",), fg="blue")
    assert result == "\x1b[34;1mbold text\x1b[0m"


def test_colorize_hex_fg_and_bg() -> None:
    result = _colorize("hi", opts=("bold",), fg="#fb4934", bg="#1d2021")
    assert result == "\x1b[38;2;251;73;52;48;2;29;32;33;1mhi\x1b[0m"


def test_colorize_plain_when_no_codes() -> None:
    assert _colorize("") == ""
    assert _colorize("plain") == "plain"


@pytest.mark.parametrize(
    ("kwargs", "match"),
    [
        ({"fg": "unknown"}, "Invalid foreground color or hex"),
        ({"bg": "unknown"}, "Invalid background color or hex"),
        ({"opts": ("unknown",)}, "Invalid style option"),
        ({"opts": ("reset",)}, "Invalid style option"),
    ],
)
def test_colorize_invalid_arguments_raise_value_error(
    kwargs: dict[str, object], match: str
) -> None:
    with pytest.raises(ValueError, match=match):
        _colorize("text", **kwargs)  # type: ignore[arg-type]


def test_hex_to_rgb_valid() -> None:
    assert _hex_to_rgb("#fb4934") == (251, 73, 52)
    assert _hex_to_rgb("fb4934") == (251, 73, 52)
    assert _hex_to_rgb("#f0a") == (255, 0, 170)


@pytest.mark.parametrize("bad_hex", ["", "#", "#12", "#12345", "#1234567", "#zzzzzz"])
def test_hex_to_rgb_invalid_raises_value_error(bad_hex: str) -> None:
    with pytest.raises(ValueError, match="Invalid hex color format"):
        _hex_to_rgb(bad_hex)


def test_predefined_color_functions() -> None:
    assert red("test") == "\x1b[31mtest\x1b[0m"
    assert green("test") == "\x1b[32mtest\x1b[0m"
    assert blue("test") == "\x1b[34mtest\x1b[0m"


def test_create_color_custom() -> None:
    custom_fn = create_color(opts=("bold", "underscore"), fg="magenta")
    result = custom_fn("custom")
    assert result == "\x1b[35;1;4mcustom\x1b[0m"


def test_create_color_hex_and_empty() -> None:
    hex_fn = create_color(fg="#458588", bg="#000")
    assert hex_fn("ok") == "\x1b[38;2;69;133;136;48;2;0;0;0mok\x1b[0m"
    noop_fn = create_color()
    assert noop_fn("raw") == "raw"
