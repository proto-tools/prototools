from collections.abc import Callable
from functools import partial
from random import Random
from textwrap import dedent

from ..colors import resolve_color
from ..core.constants import BORDER
from ..core.letters import CHARACTERS, PANEL
from .format import ansi_length, get_align_char, text_width, wrap_text

type ColorSpec = str | Callable[[str], str]


def _render_line(
    line: str, width: int, align: str, color: Callable[[str], str], border: str
) -> str:
    """Render a single interior line of a textbox with proper alignment
    and colors.

    Args:
        line (str): The text content of the line to render.
        width (int): The maximum width available for the text
            content.
        align (str): Python format specifier for alignment
            (``<``, ``^``, ``>``).
        color (Callable[[str], str]): A color mapping function to
            apply foreground colors.
        border (str): The vertical border character or string
            used on the sides.

    Returns:
        str: The fully formatted and aligned interior line wrapped in
        vertical borders.

    Examples:
        >>> from prototools.colors import red
        >>> render_line("Hello", 10, "^", red, "|")
        '|    Hello   |'
    """
    content = f"{line:{align}{width + ansi_length(line)}}"
    return f"{border} {color(content)} {border}"


def text_align(
    text: str,
    width: int = 47,
    align: str = "right",
    style: str | None = None,
    fg: ColorSpec | None = None,
    bg: ColorSpec | None = None,
) -> str:
    """Align text within a specified width, padding the sides with a
    border style.

    Similar to Python's ``rjust``, ``ljust``, and center methods, but
    with custom border filling.

    Args:
        text (str): Text to display.
        width (int): Total width of the output line. Defaults to ``47``.
        align (str): Alignment of the text (``center``, ``left``,
            ``right``). Defaults to ``right``.
        style (str | None): Border style name, or fallback character
            (``=``). Defaults to ``None``.
        fg (ColorSpec | None): Foreground color applied only to ``text``.
        bg (ColorSpec | None): Foreground color applied to the border.

    Returns:
        str: The aligned text string padded with borders.

    Raises:
        ValueError: If ``width`` is less than 1, alignment is invalid,
        or the border style does not exist.

    Examples:
        >>> print(text_align("Test")
        ========================================== Test

        >>> print(text_align("Test", width=20, align="center"))
        ======= Test =======

        >>> print(text_align("Test", width=20, align="left"))
        Test ===============

        >>> print(text_align("Test", width=20, align="right"))
        =============== Test
    """
    if width < 1:
        raise ValueError("width must be at least 1")
    if align not in ("left", "center", "right"):
        raise ValueError(
            f"invalid alignment: {align!r}; expected 'left', 'center', or 'right'"
        )
    if style is not None:
        if style not in BORDER.get("horizontal", {}):
            raise ValueError(f"invalid border style: {style!r}")
        border_char = BORDER["horizontal"][style]
    else:
        border_char = "="
    text_color = resolve_color(fg)
    border_color = resolve_color(bg)
    colored_text = text_color(text)
    colored_border = lambda value: border_color(value)
    available = width - text_width(text) - 2
    if available < 0:
        return colored_text
    if align == "left":
        right = available + 1
        return f"{colored_text} {colored_border(border_char * right)}"
    if align == "right":
        left = available + 1
        return f"{colored_border(border_char * left)} {colored_text}"
    left = available // 2
    right = available - left
    return (
        f"{colored_border(border_char * left)} "
        f"{colored_text} "
        f"{colored_border(border_char * right)}"
    )


def textbox(
    text: str,
    width: int = 47,
    style: str = "light",
    align: str = "center",
    fg: ColorSpec | None = None,
    bg: ColorSpec | None = None,
    ml: int = 0,
    light: bool = True,
) -> str:
    """Draw a box containing text with automatic wrapping and alignment.

    Args:
        text (str): Text to display. Multiple lines are supported.
        width (int, optional): Total width of the box, excluding left
            margin. Defaults to ``47``.
        style (str, optional): Border style name available in ``BORDER``.
            Defaults to ``light``.
        align (str, optional): Horizontal alignment (``center``,
            ``left``, ``right``). Defaults to ``center``.
        fg (ColorSpec | None): Foreground color applied to the text. Defaults
            to ``None``.
        bg (ColorSpec | None): Background color applied to the box border.
            Defaults to ``None``.
        ml (int): Left margin spacing before the box. Defaults to ``0``.
        light (bool): If ``True``, compacts padding. If ``False``, adds
            top/bottom empty lines. Defaults to ``True``.

    Returns:
        str: The rendered box as a string.

    Raises:
        ValueError: If width is less than ``4``, ml is negative, or
        alignment is invalid.

    Examples:

        >>> print(textbox("ProtoTools", width=30, bg="red", fg="white"))
        ┌────────────────────────────┐
        │         ProtoTools         │
        └────────────────────────────┘
    """
    if width < 4:
        raise ValueError("width must be at least 4")
    if ml < 0:
        raise ValueError("ml must be greater than or equal to 0")
    if style not in BORDER.get("horizontal", {}):
        raise ValueError(f"invalid border style: {style!r}")
    border_color = resolve_color(bg)
    text_color = resolve_color(fg)
    border = {
        "top_left": border_color(BORDER["top_left"][style]),
        "horizontal": border_color(BORDER["horizontal"][style]),
        "top_right": border_color(BORDER["top_right"][style]),
        "vertical": border_color(BORDER["vertical"][style]),
        "bottom_left": border_color(BORDER["bottom_left"][style]),
        "bottom_right": border_color(BORDER["bottom_right"][style]),
    }
    content_width = width - 4
    margin_left = " " * ml
    lines = wrap_text(text, content_width)
    if not lines:
        lines = [""]
    alignment_format = get_align_char(align)
    top = (
        f"{margin_left}"
        f"{border['top_left']}"
        f"{border['horizontal'] * (width - 2)}"
        f"{border['top_right']}"
    )
    bottom = (
        f"{margin_left}"
        f"{border['bottom_left']}"
        f"{border['horizontal'] * (width - 2)}"
        f"{border['bottom_right']}"
    )
    empty_line = (
        f"{margin_left}{border['vertical']}{' ' * (width - 2)}{border['vertical']}"
    )
    output = [top]
    if not light:
        output.append(empty_line)
    v_border = border["vertical"]
    render = partial(
        _render_line,
        width=content_width,
        align=alignment_format,
        color=text_color,
        border=v_border,
    )
    output.extend(f"{margin_left}{render(line)}" for line in lines)
    if not light:
        output.append(empty_line)
    output.append(bottom)
    return "\n".join(output)


def _generate_bytes_for_seed(seed: int, message: str) -> bytearray:
    """Generates a pseudo-random encrypted byte sequence for a given
    message and seed.

    Args:
        seed (int): The seed value for the pseudo-random generator.
        message (str): The secret message to encode.

    Returns:
        bytearray: The obfuscated byte sequence.
    """
    data = Random(seed)
    garbage = Random(34988394)
    result = bytearray()
    i = 0
    while i < len(message):
        c = message[i]
        if data.randrange(2):
            result.append(data.randrange(256) ^ ord(c))
            i += 1
        else:
            result.append(garbage.randrange(256))
    return result


def secret_message(message: str = "prototools 0.1.32.9") -> None:
    """Generates code that has a secret message when executed. To used
    it, copy the generated code and execute it in another file.

    Args:
        message (str): Secret message. Defaults to
            ``prototools 0.1.32.9``.

    Returns:
        None

    Example:

        >>> secret_message("Hello World!")

    Output::

            import random

            random.seed(69420)
            print(''.join(chr(random.randrange(256) ^ c)
                for c in bytes.fromhex(
                    'EA8760D97CD68CB754E490D68D376C1997BBF9BD363BCE05CD85'
                    )
                if random.randrange(2))
            )

    """
    seed = 69420
    print(
        dedent(f"""\
    import random

    random.seed({seed})
    print(''.join(chr(random.randrange(256) ^ c)
        for c in bytes.fromhex(
            {_generate_bytes_for_seed(seed, message).hex().upper()!r}
            )
        if random.randrange(2)))""")
    )


def write_letters(text: str) -> None:
    """Prints ASCII banner letters for the given text.

    Args:
        text (str): The string to render in banner letters.

    Returns:
        None

    Example:

        >>> write_letters("Prototools")
         _____            _         _              _
        |  _  | ___  ___ | |_  ___ | |_  ___  ___ | | ___
        |   __||  _|| . ||  _|| . ||  _|| . || . || ||_ -|
        |__|   |_|  |___||_|  |___||_|  |___||___||_||___|

    """
    fallback_char = ["     "] * 6
    result_lines: list[str] = []
    for i in range(6):
        row_str = ""
        for char in text:
            char_lines = CHARACTERS.get(
                char, CHARACTERS.get(char.lower(), fallback_char)
            )
            row_str += char_lines[i]
        result_lines.append(row_str)
    print("\n".join(result_lines))


def write_letters_custom(text: str, n: int, color: Callable) -> None:
    """Prints ASCII banner letters for the given text, applying a custom
    color to a specific character index.

    Args:
        text (str): The string to render in banner letters.
        n (int): The index of the character in the text to highlight
            with color.
        color (Callable[[str], str]): A color mapping function to apply
            styles.

    Returns:
        None

    Example:
        >>> from prototools.colorize import red
        >>> write_letters_custom("Hello", 1, red)
    """
    fallback_char = ["     "] * 6
    result_lines: list[str] = []
    for i in range(6):
        row_str = ""
        for j, char in enumerate(text):
            char_lines = CHARACTERS.get(
                char, CHARACTERS.get(char.lower(), fallback_char)
            )
            fragment = char_lines[i]
            if j == n:
                row_str += color(fragment)
            else:
                row_str += fragment
        result_lines.append(row_str)
    print("\n".join(result_lines))


def panel(text: str, fg: str | None = None, bg: str | None = None) -> None:
    """Render text as a matrix LED panel effect.

    Args:
        text (str): Text to render.
        fg (str, optional): Foreground color.
        bg (str, optional): Background color.

    Returns:
        None

    Example:

        >>> panel("ABC")
        ░░██████░░░░████████░░░░░░████████░░
        ██░░░░░░██░░██░░░░░░██░░██░░░░░░░░░░
        ██░░░░░░██░░██░░░░░░██░░██░░░░░░░░░░
        ██░░░░░░██░░████████░░░░██░░░░░░░░░░
        ██████████░░██░░░░░░██░░██░░░░░░░░░░
        ██░░░░░░██░░██░░░░░░██░░██░░░░░░░░░░
        ██░░░░░░██░░████████░░░░░░████████░░
    """
    fg = "██" if fg is None else fg
    bg = "░░" if bg is None else bg
    empty_char = [[0] * 5 for _ in range(7)]
    width = len(text) * 6
    display = [[bg for _ in range(width)] for _ in range(7)]
    for i, char in enumerate(text):
        char_matrix = PANEL.get(char, PANEL.get(char.lower(), empty_char))
        for j, row in enumerate(char_matrix):
            for k, col in enumerate(row):
                if col == 1:
                    display[j][i * 6 + k] = fg
    print("\n".join("".join(row) for row in display))
