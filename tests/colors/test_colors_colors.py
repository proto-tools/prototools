from importlib import resources
from pathlib import Path

import pytest

from prototools.colors import blue, color_theme, gruvbox, red, solarized
from prototools.colors.base import (
    Color,
    ColorPalette,
    InvalidColorError,
    ThemeNotFoundError,
    _validate_hex_color,
)
from prototools.colors.colorize import _colorize, _hex_to_rgb


@pytest.mark.parametrize(
    "bad_hex", ["", "#12", "#12345", "#1234567", "#zzzzzz", "12345"]
)
def test_invalid_hex_raises_invalid_color_error(bad_hex: str) -> None:
    with pytest.raises(InvalidColorError):
        Color(bad_hex)


@pytest.mark.parametrize("bad_type", [None, 123, [" #fff "]])
def test_non_string_hex_raises_invalid_color_error(bad_type: object) -> None:
    with pytest.raises(InvalidColorError):
        _validate_hex_color(bad_type)  # type: ignore[arg-type]


def test_color_theme_default_and_mapping() -> None:
    default_palette = color_theme()
    assert isinstance(default_palette, ColorPalette)
    direct_palette = color_theme({"accent": "#00aaff"})
    assert direct_palette.accent == "#00aaff"


def test_color_theme_builtin_by_name() -> None:
    theme_files = [
        entry.name
        for entry in resources.files("prototools.colors.themes").iterdir()
        if entry.name.endswith(".toml")
    ]
    assert theme_files
    theme_name = Path(theme_files[0]).stem
    palette = color_theme(theme_name)
    assert isinstance(palette, ColorPalette)


def test_color_theme_missing_builtin_raises_theme_not_found() -> None:
    with pytest.raises(ThemeNotFoundError):
        color_theme("nonexistent_theme_name_xyz")


def test_colorize_errors_and_hex_to_rgb() -> None:
    assert _hex_to_rgb("#f0a") == (255, 0, 170)
    assert _hex_to_rgb("0080ff") == (0, 128, 255)
    assert _colorize("") == ""
    with pytest.raises(ValueError, match="Invalid foreground color"):
        _colorize("hi", fg="not_a_color")
    with pytest.raises(ValueError, match="Invalid background color"):
        _colorize("hi", bg="not_a_color")
    with pytest.raises(ValueError, match="Invalid style option"):
        _colorize("hi", opts=("unknown_opt",))


def test_color_palette_repr() -> None:
    flat_palette = ColorPalette({"a": "#111", "b": "#222"})
    nested_palette = ColorPalette({"bright": {"red": "#111"}})
    assert "ColorPalette" in repr(flat_palette)
    assert "2 colors" in repr(flat_palette)
    assert "ColorPalette" in repr(nested_palette)
    assert "sections" in repr(nested_palette)


def test_color_palette_flat():
    colors = {"primary": "#000000", "secondary": "#ffffff"}
    palette = ColorPalette(colors)
    assert palette.primary == "#000000"
    assert palette.secondary == "#ffffff"
    assert "<ColorPalette" in repr(palette)


def test_color_palette_flat_hex() -> None:
    data = {"RED_500": "#ef4444", "blue_500": "#3b82f6"}
    palette = ColorPalette(data)
    assert palette.red_500 == "#ef4444"
    assert palette.blue_500 == "#3b82f6"


def test_color_palette_nested():
    data = {"normal": {"red": "#ff0000", "green": "#00ff00"}}
    palette = ColorPalette(data)
    assert isinstance(palette.normal, ColorPalette)
    assert palette.normal.red == "#ff0000"
    assert palette.normal.green == "#00ff00"


def test_color_palette_nested_hex() -> None:
    data = {
        "bright": {"red": "#fb4934", "green": "#b8bb26"},
        "primary": {"background": "#1d2021"},
    }
    palette = ColorPalette(data)
    assert palette.bright.red == "#fb4934"
    assert palette.bright.green == "#b8bb26"
    assert palette.primary.background == "#1d2021"


def test_color_is_string() -> None:
    color = Color("#458588")
    assert isinstance(color, str)
    assert color == "#458588"
    assert str(color) == "#458588"


def test_color_normalizes_hex_without_hash() -> None:
    color = Color("458588")
    assert color == "#458588"
    assert isinstance(color, str)


def test_color_supports_short_hex() -> None:
    color = Color("#fff")
    assert color == "#fff"


def test_color_is_callable() -> None:
    color = Color("#458588")
    result = color("Hello")
    assert result == "\x1b[38;2;69;133;136mHello\x1b[0m"


def test_color_can_be_called_with_empty_text() -> None:
    color = Color("#458588")
    result = color()
    assert result == "\x1b[38;2;69;133;136m\x1b[0m"


def test_color_background() -> None:
    color = Color("#458588")
    result = color.background("Hello")
    assert result == "\x1b[48;2;69;133;136mHello\x1b[0m"


def test_color_background_with_foreground() -> None:
    color = Color("#458588")
    result = color.background("Hello", fg="#ffffff")
    assert result == "\x1b[38;2;255;255;255;48;2;69;133;136mHello\x1b[0m"


def test_color_with_style() -> None:
    color = Color("#458588")
    result = color("Hello", opts=("bold",))
    assert result == "\x1b[38;2;69;133;136;1mHello\x1b[0m"


def test_color_with_norest() -> None:
    color = Color("#458588")
    result = color("Hello", opts=("norest",))
    assert result == "\x1b[38;2;69;133;136mHello"


def test_color_palette_colors_are_callable() -> None:
    palette = ColorPalette({"normal": {"blue": "#458588", "red": "#cc241d"}})
    assert isinstance(palette.normal.blue, Color)
    assert isinstance(palette.normal.red, Color)
    assert palette.normal.blue("Hello") == ("\x1b[38;2;69;133;136mHello\x1b[0m")
    assert palette.normal.red("Error") == ("\x1b[38;2;204;36;29mError\x1b[0m")


def test_color_palette_normal_shortcut() -> None:
    palette = ColorPalette({"normal": {"blue": "#458588", "red": "#cc241d"}})
    assert palette.blue == palette.normal.blue
    assert palette.red == palette.normal.red


def test_color_palette_normal_shortcut_is_callable() -> None:
    palette = ColorPalette({"normal": {"blue": "#458588"}})
    assert palette.blue("Hello") == palette.normal.blue("Hello")


def test_color_palette_does_not_shadow_explicit_attributes() -> None:
    palette = ColorPalette({"normal": {"blue": "#458588"}, "blue": "#ffffff"})
    assert palette.blue == "#ffffff"
    assert palette.blue != palette.normal.blue


def test_color_palette_missing_attribute() -> None:
    palette = ColorPalette({"red": "#ff0000"})
    with pytest.raises(AttributeError) as exc_info:
        _ = palette.non_existent_color
    assert "'ColorPalette' object has no attribute 'non_existent_color'" in str(
        exc_info.value
    )


def test_load_toml_theme(tmp_path: Path) -> None:
    toml_content = """
    [colors.normal]
    black = "#000000"
    white = "#ffffff"
    """
    toml_file = tmp_path / "custom_theme.toml"
    toml_file.write_text(toml_content)
    theme = color_theme(toml_file)
    assert theme.normal.black == "#000000"
    assert theme.normal.white == "#ffffff"
    assert isinstance(theme.normal.black, Color)
    assert isinstance(theme.normal.white, Color)
    assert theme.black("Black") == ("\x1b[38;2;0;0;0mBlack\x1b[0m")
    assert theme.white("White") == ("\x1b[38;2;255;255;255mWhite\x1b[0m")


def test_load_toml_theme_file_not_found():
    with pytest.raises(FileNotFoundError):
        color_theme("non_existent_file.toml")


def test_default_toml_themes():
    assert hasattr(solarized, "normal")
    assert hasattr(solarized.normal, "red")
    assert hasattr(gruvbox, "normal")
    assert hasattr(gruvbox.normal, "red")


def test_gruvbox_normal_colors() -> None:
    assert gruvbox.normal.black == "#1d2021"
    assert gruvbox.normal.blue == "#458588"
    assert gruvbox.normal.cyan == "#689d6a"
    assert gruvbox.normal.green == "#98971a"
    assert gruvbox.normal.magenta == "#b16286"
    assert gruvbox.normal.red == "#cc241d"
    assert gruvbox.normal.white == "#a89984"
    assert gruvbox.normal.yellow == "#d79921"


def test_gruvbox_bright_colors() -> None:
    assert gruvbox.bright.black == "#928374"
    assert gruvbox.bright.blue == "#83a598"
    assert gruvbox.bright.cyan == "#8ec07c"
    assert gruvbox.bright.green == "#b8bb26"
    assert gruvbox.bright.magenta == "#d3869b"
    assert gruvbox.bright.red == "#fb4934"
    assert gruvbox.bright.white == "#ebdbb2"
    assert gruvbox.bright.yellow == "#fabd2f"


def test_gruvbox_normal_shortcuts() -> None:
    assert gruvbox.blue == gruvbox.normal.blue
    assert gruvbox.red == gruvbox.normal.red
    assert gruvbox.green == gruvbox.normal.green
    assert gruvbox.yellow == gruvbox.normal.yellow


def test_gruvbox_colorize() -> None:
    assert gruvbox.blue("Hello") == ("\x1b[38;2;69;133;136mHello\x1b[0m")
    assert gruvbox.red("Error") == ("\x1b[38;2;204;36;29mError\x1b[0m")


def test_gruvbox_bright_colorize() -> None:
    assert gruvbox.bright.blue("Hello") == ("\x1b[38;2;131;165;152mHello\x1b[0m")
    assert gruvbox.bright.red("Error") == ("\x1b[38;2;251;73;52mError\x1b[0m")


def test_gruvbox_primary_colors() -> None:
    assert gruvbox.primary.background == "#1d2021"
    assert gruvbox.primary.foreground == "#ebdbb2"


def test_gruvbox_primary_background() -> None:
    assert gruvbox.primary.background.background("Hello") == (
        "\x1b[48;2;29;32;33mHello\x1b[0m"
    )


def test_standard_blue_remains_available() -> None:
    assert blue("Hello") == "\x1b[34mHello\x1b[0m"


def test_standard_red_remains_available() -> None:
    assert red("Error") == "\x1b[31mError\x1b[0m"


def test_theme_color_is_distinct_from_standard_color() -> None:
    assert gruvbox.blue("Hello") != blue("Hello")
    assert gruvbox.red("Error") != red("Error")
