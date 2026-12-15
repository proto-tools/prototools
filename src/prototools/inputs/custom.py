from __future__ import annotations

from ..keyboard.base import Keyboard


def _render_line(prefix: str, user_input: str, suffix: str, *, clear_width: int) -> int:
    """Render ``prefix + user_input + ' ' + suffix`` and place cursor after input.

    Args:
        prefix (str): Text rendered before the user's input.
        user_input (str): Current text entered by the user.
        suffix (str): Text rendered after the user's input.
        clear_width (int): Previous rendered line width to overwrite with
            spaces before redrawing.

    Returns:
        int: Character length of the rendered line.
    """
    line = f"{prefix}{user_input} {suffix}"
    cursor_pos = f"{prefix}{user_input}"
    blank = " " * max(clear_width, len(line))
    print(f"\r{blank}\r{line}\r{cursor_pos}", end="", flush=True)
    return len(line)


def _decode_key(key: str | bytes) -> str | None:
    """Convert a raw key into a printable character, or ``None`` if ignored.

    Args:
        key (str | bytes): Raw key or byte sequence returned by the
            keyboard reader.

    Returns:
        str | None: A single printable string character if valid, or
        ``None`` when decoding fails or the character is non-printable.
    """
    if isinstance(key, bytes):
        try:
            char = key.decode("utf-8")
        except UnicodeDecodeError:
            return None
    else:
        char = key
    return char if char.isprintable() else None


def custom_input(
    prefix: str = "", suffix: str = "", *, keyboard: type[Keyboard] = Keyboard
) -> str:
    """Read text interactively while displaying ``prefix`` before and ``suffix`` after.

    Redraws the current line on each keypress, supports backspace editing,
    ignores invalid UTF-8 and non-printable characters, and finishes when
    an enter key is detected.

    Args:
        prefix (str): Text rendered before the user's input.
            Defaults to ``""``.
        suffix (str): Text rendered after the user's input.
            Defaults to ``""``.
        keyboard (type[Keyboard]): Keyboard class used to read raw keys.
            Defaults to :class:`Keyboard`.

    Returns:
        str: The text entered by the user before pressing Enter.

    Raises:
        StopIteration: If ``keyboard.read()`` exhausts a finite input
            stream before an enter key is received.
    """
    user_input = ""
    clear_width = _render_line(prefix, user_input, suffix, clear_width=0)
    while True:
        key = keyboard.read()
        if key in keyboard.BACKSPACE:
            user_input = user_input[:-1]
        elif keyboard.is_enter(key):
            break
        else:
            char = _decode_key(key)
            if char is not None:
                user_input += char
        clear_width = _render_line(
            prefix,
            user_input,
            suffix,
            clear_width=clear_width,
        )
    print()
    return user_input
