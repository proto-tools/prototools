import os
from collections.abc import Callable, Iterable
from typing import Final

os.system("")

ANSI_RESET: Final[str] = "0"
COLORS: Final[tuple[str, ...]] = (
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
)
FG_CODES: Final[dict[str, str]] = {color: f"3{i}" for i, color in enumerate(COLORS)}
BG_CODES: Final[dict[str, str]] = {color: f"4{i}" for i, color in enumerate(COLORS)}
STYLE_CODES: Final[dict[str, str]] = {
    "bold": "1",
    "underscore": "4",
    "blink": "5",
    "reverse": "7",
    "conceal": "8",
}


def _hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    """Convert hex string (e.g., ``#fb4934``) to RGB tuple ``(251, 73, 52)``.

    Supports both ``#RRGGBB`` and ``#RGB``.

    Args:
        hex_str (str): The hexadecimal color string.

    Returns:
        tuple[int, int, int]: A tuple of RGB integer values (``0-255``).

    Raises:
        ValueError: If the hex format is invalid or has an incorrect length.
    """
    hex_str = hex_str.lstrip("#")
    if len(hex_str) == 3:
        hex_str = "".join(char * 2 for char in hex_str)
    if len(hex_str) != 6:
        raise ValueError(f"Invalid hex color format: '{hex_str}'")
    try:
        return (int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))
    except ValueError as exc:
        raise ValueError(f"Invalid hex color format: '{hex_str}'") from exc


def _colorize(
    text: str = "",
    opts: Iterable[str] = (),
    *,
    fg: str | None = None,
    bg: str | None = None,
) -> str:
    """Internal helper to apply ANSI escape codes to text (supports
    basic & hex/truecolor).

    Args:
        text (str): Text to be colorized. Defaults to ``""``.
        opts (Iterable[str], optional): Style options (e.g., ``bold"``).
            Defaults to ``()``.
        fg (str | None): Foreground color name or hex code. Defaults to
            ``None``.
        bg (str | None): Background color name or hex code. Defaults to
            ``None``.

    Returns:
        str: ANSI-formatted string.

    Raises:
        ValueError: If an invalid color, hex format, or style option is
        provided.
    """
    options = tuple(opts)
    codes: list[str] = []
    if text == "" and options == ("reset",):
        return f"\x1b[{ANSI_RESET}m"
    if fg is not None:
        if fg.startswith("#"):
            r, g, b = _hex_to_rgb(fg)
            codes.append(f"38;2;{r};{g};{b}")
        elif fg in FG_CODES:
            codes.append(FG_CODES[fg])
        else:
            raise ValueError(f"Invalid foreground color or hex: '{fg}'")
    if bg is not None:
        if bg.startswith("#"):
            r, g, b = _hex_to_rgb(bg)
            codes.append(f"48;2;{r};{g};{b}")
        elif bg in BG_CODES:
            codes.append(BG_CODES[bg])
        else:
            raise ValueError(f"Invalid background color or hex: '{bg}'")
    for option in options:
        if option == "norest":
            continue
        if option not in STYLE_CODES:
            raise ValueError(f"Invalid style option: '{option}'")
        codes.append(STYLE_CODES[option])
    if not codes:
        return text
    prefix = f"\x1b[{';'.join(codes)}m"
    if "norest" in options:
        return f"{prefix}{text}"
    return f"{prefix}{text}\x1b[{ANSI_RESET}m"


def create_color(
    fg: str | None = None, bg: str | None = None, *, opts: Iterable[str] = ()
) -> Callable[[str], str]:
    """Create a callable that applies ANSI formatting.

    Args:
        fg (str | None): Foreground color. Defaults to ``None``.
        bg (str | None): Background color. Defaults to ``None``.
        opts (Iterable[str], optional): Style options like ``bold``,
            ``underscore``, ``reverse``, etc. Defaults to ``()``.

    Returns:
        Callable[[str], str]: A callable that takes a string and returns
        it colorized.

    Examples:
        >>> print(create_color("red")("Error"))
        >>> print(create_color("white", "red")("Error"))
        >>> print(create_color(bg="blue")("Info"))
    """
    return lambda text: _colorize(text, tuple(opts), fg=fg, bg=bg)
