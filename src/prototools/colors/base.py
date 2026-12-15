from __future__ import annotations

import re
import tomllib
from collections.abc import Iterable, Mapping
from importlib import resources
from pathlib import Path
from typing import Any, Self

from .colorize import _colorize

HEX_PATTERN = re.compile(r"^#?(?:[A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$")


class ColorError(Exception):
    """Base exception for all color and theme-related errors."""


class ThemeNotFoundError(ColorError, FileNotFoundError):
    """Raised when a color theme TOML file cannot be found."""


class InvalidColorError(ColorError, ValueError):
    """Raised when a color string is not a valid hex format."""


def _validate_hex_color(color: str) -> None:
    """Helper validator to check if a string is a valid hex color code
    (e.g., ``#ff0000`` or ``#f00``).

    Args:
        color (str): The color value string to validate.

    Raises:
        InvalidColorError: If color is not a string or has an invalid
        format.
    """
    if not isinstance(color, str):
        raise InvalidColorError(
            f"Color value must be a string, got {type(color).__name__}"
        )
    if not HEX_PATTERN.fullmatch(color):
        raise InvalidColorError(
            f"Invalid hex color format: {color!r}. Expected format like '#RRGGBB'."
        )


class Color(str):
    """A hexadecimal color that can also be used to colorize text.

    ``Color`` behaves like a regular string while also being callable.

    Examples:
        >>> red = Color("#fb4934")
        >>> red
        '#fb4934'
        >>> red("Error")
        '\\x1b[38;2;251;73;52mError\\x1b[0m'
    """

    def __new__(cls, value: str) -> Self:
        _validate_hex_color(value)
        normalized = value if value.startswith("#") else f"#{value}"
        return super().__new__(cls, normalized)

    def __call__(
        self, text: str = "", *, bg: str | None = None, opts: Iterable[str] = ()
    ) -> str:
        """Colorize text using this color as the foreground.

        Args:
            text (str): Text to colorize.
            bg (str | None): Optional background color.
            opts (Iterable[str]): Optional ANSI style options.

        Returns:
            str: ANSI-formatted string.
        """
        return _colorize(text, opts, fg=self, bg=bg)

    def background(
        self, text: str = "", *, fg: str | None = None, opts: Iterable[str] = ()
    ) -> str:
        """Colorize text using this color as the background."""
        return _colorize(text, opts, fg=fg, bg=self)


class ColorPalette:
    """Hierarchical container for theme colors.

    Nested mappings are exposed as nested ``ColorPalette`` instances,
    while hexadecimal values are normalized to include ``#``.

    Example:
        >>> palette = ColorPalette(
        ...     {"primary": "#ff0000", "menu": {"selected": "#00ff00"}}
        ... )
        >>> palette.primary
        '#ff0000'
        >>> palette.menu.selected
        '#00ff00'
    """

    def __init__(self, data: Mapping[str, Any]) -> None:
        for key, value in data.items():
            setattr(self, key.lower(), self._convert(value))

    @staticmethod
    def _convert(value: Any) -> Any:
        """Convert mapping nodes to sub-palettes or validate hex color
        codes.

        Args:
            value (Any): Value to convert.

        Returns:
            Any: A nested ``ColorPalette``, normalized hex string, or
            raw value.
        """
        if isinstance(value, Mapping):
            return ColorPalette(value)
        if isinstance(value, str):
            return Color(value)
        return value

    def __getattr__(self, name: str) -> Any:
        """Shortcut: ``palette.blue`` resolves to ``palette.normal.blue``"""
        normal = self.__dict__.get("normal")
        if isinstance(normal, ColorPalette):
            try:
                return vars(normal)[name.lower()]
            except KeyError:
                pass
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )

    def __repr__(self) -> str:
        values = vars(self)
        if any(isinstance(value, ColorPalette) for value in values.values()):
            return f"<{type(self).__name__} sections={list(values)}>"
        return f"<{type(self).__name__} ({len(values)} colors)>"


def _load_theme_file(path: Path) -> dict[str, Any]:
    """Load and parse a TOML theme file.

    Args:
        path (Path): Path to the TOML theme file.

    Returns:
        dict[str, Any]: Parsed TOML content dictionary.
    """
    with path.open("rb") as file:
        return tomllib.load(file)


def _builtin_theme_path(name: str) -> Path:
    """Return the path of a built-in theme.

    Args:
        name (str): Built-in theme name.

    Returns:
        Path: Resolved Path object for the built-in theme file.

    Raises:
        ThemeNotFoundError: If the built-in theme does not exist.
    """
    theme_name = name if name.endswith(".toml") else f"{name}.toml"
    path = resources.files("prototools.colors.themes").joinpath(theme_name)
    if not path.is_file():
        raise ThemeNotFoundError(
            f"Built-in theme {theme_name!r} not found in package themes."
        )
    return Path(str(path))


def _is_explicit_path(value: str) -> bool:
    """Return whether a string looks like an explicit filesystem path.

    Args:
        value (str): String value to check.

    Returns:
        bool: ``True`` if it contains slashes or ends with ``.toml``.
    """
    return "/" in value or "\\" in value or value.endswith(".toml")


def _resolve_theme(file_path: str | Path) -> Path:
    """Resolve an external path or built-in theme name.

    Args:
        file_path (str | Path): Path or theme name identifier.

    Returns:
        Path: Resolved filesystem Path.

    Raises:
        ThemeNotFoundError: If an explicit path doesn't exist.
    """
    path = Path(file_path)
    if path.is_file():
        return path
    value = str(file_path)
    if _is_explicit_path(value):
        raise ThemeNotFoundError(f"Theme file not found: {path}")
    return _builtin_theme_path(value)


def _normalize_theme(data: Mapping[str, Any]) -> Mapping[str, Any]:
    """Extract the color mapping from a parsed theme.

    Args:
        data (Mapping[str, Any]): Raw loaded theme dictionary.

    Returns:
        Mapping[str, Any]: Normalized color mapping dictionary.
    """
    if set(data) == {"colors"}:
        return data["colors"]
    return data


def color_theme(source: str | Path | Mapping[str, Any] | None = None) -> ColorPalette:
    """Load a color theme from a TOML file or built-in package theme.

    Args:
        source (str | Path | Mapping[str, Any] | None):
            Theme source. Defaults to ``None``.

            - ``None`` loads the default built-in theme.
            - ``str`` may be a built-in theme name or a TOML path.
            - ``Path`` specifies an external TOML file.
            - ``Mapping`` provides colors directly.

    Returns:
        ColorPalette: A :class:`~prototools.colors.base.ColorPalette`
        containing the theme colors.

    Raises:
        ThemeNotFoundError: If the requested theme cannot be found.
        InvalidColorError: If a theme contains an invalid hexadecimal
            color.

    Examples:

        >>> color_theme()
        <ColorPalette (...)>
        >>> color_theme("monokai")
        <ColorPalette (...)>
        >>> color_theme({"primary": "#ff0000"}).primary
        '#ff0000'
    """
    if isinstance(source, Mapping):
        return ColorPalette(source)
    if source is None:
        theme_path = _builtin_theme_path("default")
    else:
        theme_path = _resolve_theme(source)
    data = _load_theme_file(theme_path)
    return ColorPalette(_normalize_theme(data))
