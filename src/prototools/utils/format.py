from collections.abc import Iterator

from ..core.constants import ANSI_ESCAPE, ANSI_RE


def strip_ansi(string: str) -> str:
    """Remove ANSI escape sequences from a string.

    Args:
        string (str): String of characters.

    Returns:
        str: String of characters without ANSI codes.

    Examples:
        >>> strip_ansi("\\x1b[31mHello\\x1b[0m World")
        'Hello World'
    """
    return ANSI_ESCAPE.sub("", string)


def ansi_length(string: str) -> int:
    """Return the number of characters occupied by ANSI sequences.

    Args:
        string (str): String of characters.

    Returns:
        int: Width of ansi characters.

    Examples:
        >>> ansi_length("\\x1b[31mHello\\x1b[0m")
        9
    """
    return len(string) - len(strip_ansi(string))


def text_width(string: str) -> int:
    """Return the visible width of a string.

    Args:
        string (str): String of characters.

    Returns:
        int: Width of string (stripped ansi).

    Examples:
        >>> text_width("\\x1b[31mHello\\x1b[0m World")
        11
        >>> text_width("Hello")
        5
    """
    return len(strip_ansi(string))


def strip_string(value: str, strip: bool | str | None = None) -> str:
    """Strip whitespace or custom characters from a string.

    The argument defines the behaviour.

    Args:
        value (str): String of characters to be stripped.
        strip (bool, str, optional): If ``None``, whitespace is stripped;
            if it is a ``string``, the characters in the string are stripped;
            if ``False``, nothing is stripped.

    Returns:
        str: Stripped version of value.

    Examples:
        >>> strip_string("  hello  ", None)
        'hello'
        >>> strip_string("---hello---", "-")
        'hello'
        >>> strip_string("  hello  ", False)
        '  hello  '
    """
    if strip is None:
        return value.strip()
    if isinstance(strip, str):
        return value.strip(strip)
    return value


def _ansi_tokens(text: str) -> Iterator[str]:
    """Yield ANSI sequences and text fragments.

    Args:
        text (str): Input text containing potential ANSI codes.

    Yields:
        Iterator[str]: Chunks of ANSI sequences or text fragments.
    """
    position = 0
    for match in ANSI_RE.finditer(text):
        if match.start() > position:
            yield text[position : match.start()]
        yield match.group()
        position = match.end()
    if position < len(text):
        yield text[position:]


def _is_ansi(token: str) -> bool:
    """Return whether token is an ANSI escape sequence.

    Args:
        token (str): Token string to evaluate.

    Returns:
        bool: ``True`` if it's an ANSI sequence, else ``False``.
    """
    return ANSI_RE.fullmatch(token) is not None


def _is_reset(sequence: str) -> bool:
    """Return whether an ANSI sequence resets all SGR attributes.

    Args:
        sequence (str): ANSI sequence string.

    Returns:
        bool: ``True`` if it resets attributes, else ``False``.
    """
    return sequence in ("\x1b[0m", "\x1b[m")


def _split_long_word(word: str, width: int) -> Iterator[str]:
    """Yield chunks of a word constrained to the given width.

    Args:
        word (str): Long word to split.
        width (int): Maximum chunk width.

    Yields:
        Iterator[str]: Word chunks.
    """
    for index in range(0, len(word), width):
        yield word[index : index + width]


def wrap_ansi(text: str, width: int) -> list[str]:
    """Wrap ANSI-formatted text without unnecessarily breaking words.

    ANSI escape sequences do not contribute to the visible width.
    Words are kept intact whenever possible. Words longer than ``width``
    are split as necessary.

    Args:
        text (str): Text that may contain ANSI SGR sequences.
        width (int): Maximum visible width of each line.

    Returns:
        list[str]: Wrapped lines preserving ANSI formatting.

    Raises:
        ValueError: If width is less than ``1``.
    """
    if width < 1:
        raise ValueError("width must be at least 1")
    if not text:
        return []
    lines: list[str] = []
    current: list[str] = []
    current_width = 0
    active_styles: list[str] = []

    def reset_line() -> None:
        nonlocal current, current_width
        current = active_styles.copy()
        current_width = 0

    def flush_line() -> None:
        nonlocal current
        if current_width > 0 or len(current) > len(active_styles):
            lines.append("".join(current) + "\x1b[0m")
        reset_line()

    def append_text(value: str) -> None:
        nonlocal current_width
        current.append(value)
        current_width += len(value)

    def append_word(word: str) -> None:
        nonlocal current_width
        word_width = len(word)
        required_width = (
            (current_width + 1 + word_width) if current_width else word_width
        )
        if required_width <= width:
            if current_width:
                append_text(" ")
            append_text(word)
            return
        if current_width:
            flush_line()
        for chunk in _split_long_word(word, width):
            append_text(chunk)
            if current_width == width:
                flush_line()

    reset_line()
    for token in _ansi_tokens(text):
        if _is_ansi(token):
            current.append(token)
            if _is_reset(token):
                active_styles.clear()
            elif not active_styles or active_styles[-1] != token:
                active_styles.append(token)
            continue
        for part in token.splitlines(keepends=True):
            has_newline = part.endswith("\n")
            content_part = part[:-1] if has_newline else part
            for word in content_part.split():
                append_word(word)
            if has_newline:
                flush_line()
    if current_width > 0 or len(current) > len(active_styles) or not lines:
        lines.append("".join(current) + "\x1b[0m")
    return lines


def wrap_text(text: str, width: int) -> list[str]:
    """Wrap multi-line text while preserving words and ANSI styles.

    Args:
        text (str): Multi-line text block.
        width (int): Maximum visible width per line.

    Returns:
        list[str]: Wrapped lines preserving ANSI formatting.

    Raises:
        ValueError: If width is less than ``1``.
    """
    if width < 1:
        raise ValueError("width must be at least 1")
    if not text:
        return []
    wrapped = wrap_ansi(text, width)
    return [line for line in wrapped if text_width(line) > 0]


def get_align_char(align: str) -> str:
    """Map human-readable alignment names to Python format specifiers.

    Args:
        align (str): Alignment name. Supported values are ``left``,
            ``center`` and ``right``.

    Returns:
        str: Format specifier character (``<``, ``^``, ``>``).

    Examples:
        >>> get_align_char("center")
        '^'
        >>> get_align_char("left")
        '<'
    """
    alignment_map = {"left": "<", "center": "^", "right": ">"}
    if align not in alignment_map:
        raise ValueError(
            f"invalid alignment: {align!r}; expected 'left', 'center', or 'right'."
        )
    return alignment_map[align]


def align_text(text: str, width: int, align: str = "left") -> str:
    """Align text to a visible width while preserving ANSI sequences."""
    if align not in {"left", "center", "right"}:
        raise ValueError(
            f"invalid alignment: {align!r}; expected 'left', 'center', or 'right'."
        )
    padding = max(0, width - text_width(text))
    if align == "left":
        return text + " " * padding
    if align == "right":
        return " " * padding + text
    left = padding // 2
    return " " * left + text + " " * (padding - left)
