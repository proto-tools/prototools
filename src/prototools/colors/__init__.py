"""Color palettes

This module provides access to popular color palettes like Tailwind CSS,
Gruvbox, and Solarized. Ported configurations are inspired by the
`iTerm2-Color-Schemes`_ repository.

Built-in color themes are: ``Ayu``, ``Cobalt 2``, ``GitHub Dark``,
``Gruvbox Dark``, ``Kanagawa Dragon``, ``Material Dark``, ``Monokai Pro``,
``Solarized Dark`` and ``TokyoNight``.

Example:
    >>> from pathlib import Path
    >>> from prototools.colors import color_theme
    >>> custom_theme = color_theme(Path("path/to/my_theme.toml"))
    >>> print(custom_theme.normal.red)
    '#d11c24'

.. _iTerm2-Color-Schemes: https://github.com/mbadolato/iTerm2-Color-Schemes
"""

from collections.abc import Callable
from pathlib import Path

from .base import Color, ColorPalette, color_theme
from .colorize import create_color
from .tailwind import TAILWINDCSS

THEMES_DIR = Path(__file__).parent / "themes"
type ColorSpec = str | Callable[[str], str]

# Predefined standard color functions
black: Callable[[str], str] = create_color(fg="black")
"""Format text with black foreground color."""

red: Callable[[str], str] = create_color(fg="red")
"""Format text with red foreground color."""

green: Callable[[str], str] = create_color(fg="green")
"""Format text with green foreground color."""

yellow: Callable[[str], str] = create_color(fg="yellow")
"""Format text with yellow foreground color."""

blue: Callable[[str], str] = create_color(fg="blue")
"""Format text with blue foreground color."""

magenta: Callable[[str], str] = create_color(fg="magenta")
"""Format text with magenta foreground color."""

cyan: Callable[[str], str] = create_color(fg="cyan")
"""Format text with cyan foreground color."""

white: Callable[[str], str] = create_color(fg="white")
"""Format text with white foreground color."""

#: Gruvbox dark hard color palette.
#:
#: Example:
#:     >>> from prototools.colors import ayu
#:     >>> print(ayu.normal.red)
#:     '#ea6c73'
ayu = color_theme(THEMES_DIR / "ayu.toml")

#: Cobalt 2 color palette.
cobalt = color_theme(THEMES_DIR / "cobalt2.toml")

#: Ember Dark color palette.
ember = color_theme(THEMES_DIR / "ember.toml")

#: Catppuccin color palette.
catppuccin = color_theme(THEMES_DIR / "catppuccin.toml")

#: Everforest Dark Hard color palette.
everforest = color_theme(THEMES_DIR / "everforest.toml")

#: GitHub Dark color palette.
github = color_theme(THEMES_DIR / "github_dark.toml")

#: Gruvbox dark hard color palette.
gruvbox = color_theme(THEMES_DIR / "gruvbox_dark_hard.toml")

#: Kanagawa Dragon color palette.
kanagawa = color_theme(THEMES_DIR / "kanagawa_dragon.toml")

#: Material Dark color palette.
material = color_theme(THEMES_DIR / "material_dark.toml")

#: Monokai Pro color palette.
monokai = color_theme(THEMES_DIR / "monokai_pro.toml")

#: Solarized dark patched color palette.
solarized = color_theme(THEMES_DIR / "solarized_dark_patched.toml")

#: TokyoNight Dark color palette.
tokyonight = color_theme(THEMES_DIR / "tokyonight_night.toml")

#: Tailwind color palette.
tw = color_theme(TAILWINDCSS)


def resolve_color(color: ColorSpec | None) -> Callable[[str], str]:
    """Resolve a color specification into a colorizer function.

    A color can be supplied as:

    - ``None``: no color.
    - A color name/string understood by ``create_color``.
    - A callable colorizer, such as ``red`` or a color obtained from
      a color palette.

    Args:
        color: Color specification.

    Returns:
        Callable[[str], str]: A function that receives text and returns
        colored text.

    Example:
        >>> from prototools.colors import red
        >>> colorize = _resolve_color(red)
        >>> colorize("Hello")
    """
    if color is None:
        return lambda text: text
    if callable(color):
        return color
    return create_color(fg=color)


__all__ = [
    "Color",
    "ColorPalette",
    "ayu",
    "black",
    "blue",
    "catppuccin",
    "cobalt",
    "create_color",
    "cyan",
    "ember",
    "everforest",
    "github",
    "green",
    "gruvbox",
    "kanagawa",
    "magenta",
    "material",
    "monokai",
    "red",
    "resolve_color",
    "solarized",
    "tokyonight",
    "tw",
    "white",
    "yellow",
]
