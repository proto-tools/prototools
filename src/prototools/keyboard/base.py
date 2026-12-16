import os
import select
import sys
from collections import deque
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from enum import StrEnum
from typing import ClassVar, Final

if os.name == "nt":
    try:
        import ctypes
        import ctypes.wintypes
    except (ImportError, AttributeError):
        ctypes = None


class _GetchWindows:
    """Gets a single character from standard input on Windows."""

    def __call__(self) -> bytes:
        import msvcrt

        return msvcrt.getch()  # type: ignore[reportAttributeAccessIssue]


class _GetchUnix:
    """Gets a single character from standard input on POSIX systems."""

    def __call__(self) -> str:
        import termios
        import tty

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            return sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSANOW, old_settings)  # TCSADRAIN


class _Getch:
    """Cross-platform wrapper for reading a single key."""

    def __init__(self) -> None:
        self.impl: Callable[[], str | bytes] = (
            _GetchWindows() if os.name == "nt" else _GetchUnix()
        )

    def __call__(self) -> str | bytes:
        return self.impl()


getch = _Getch()


class KeyAction(StrEnum):
    """Logical actions mapped from user keyboard inputs."""

    UP = "UP"
    DOWN = "DOWN"
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    ENTER = "ENTER"
    ESC = "ESC"
    UNKNOWN = "UNKNOWN"


class Keyboard:
    """Cross-platform helper class for detecting keys pressed by the
    user.
    """

    IS_WINDOWS: Final[bool] = os.name == "nt"
    UP = b"H" if IS_WINDOWS else "\x1b[A"  # 65
    DOWN = b"P" if IS_WINDOWS else "\x1b[B"  # 66
    RIGHT = b"M" if IS_WINDOWS else "\x1b[C"
    LEFT = b"K" if IS_WINDOWS else "\x1b[D"
    ENTER = b"\r" if IS_WINDOWS else "\r"  # 13 else 10
    ESC = b"\x1b" if IS_WINDOWS else "\x1b"  # 27
    BACKSPACE = (b"\x08", b"\x7f") if IS_WINDOWS else ("\x08", "\x7f")  # (8, 127)
    SPECIAL_KEYS = (
        (b"\xe0", b"\x00") if IS_WINDOWS else ("\x1b",)
    )  # (224, 0) else (27, 91)
    _ESCAPE_PREFIX: Final[str] = "\x1b["
    _ESCAPE_TIMEOUT: Final[float] = 0.05
    _ACTIONS: Final[dict[str | KeyAction | bytes, KeyAction]] = {
        UP: KeyAction.UP,
        DOWN: KeyAction.DOWN,
        LEFT: KeyAction.LEFT,
        RIGHT: KeyAction.RIGHT,
        ENTER: KeyAction.ENTER,
        ESC: KeyAction.ESC,
        "\n": KeyAction.ENTER,
        "\r": KeyAction.ENTER,
        b"\n": KeyAction.ENTER,
        b"\r": KeyAction.ENTER,
        "j": KeyAction.DOWN,
        "k": KeyAction.UP,
        "h": KeyAction.LEFT,
        "l": KeyAction.RIGHT,
        "n": KeyAction.DOWN,
        "p": KeyAction.UP,
        "q": KeyAction.ESC,
    }
    _pending: ClassVar[deque[str | bytes]] = deque()

    @classmethod
    def _read_raw(cls) -> str | bytes:
        """Read one raw key, using the pending-key buffer when needed."""
        if cls._pending:
            return cls._pending.popleft()
        return getch()

    @classmethod
    def _push_pending(cls, key: str | bytes) -> None:
        """Put a key back so it can be consumed by the next read."""
        cls._pending.appendleft(key)

    @classmethod
    def _read_posix_escape_sequence(cls) -> str:
        """Read an ANSI escape sequence after receiving ESC.

        A standalone ESC is returned when no additional input arrives
        within the configured timeout.

        If another character arrives but does not form an ANSI escape
        sequence, that character is preserved for the next call to
        :meth:`read`.
        """
        fd = sys.stdin.fileno()
        ready, _, _ = select.select([fd], [], [], cls._ESCAPE_TIMEOUT)
        if not ready:
            return "\x1b"
        next_key = sys.stdin.read(1)
        if next_key != "[":
            cls._push_pending(next_key)
            return "\x1b"
        ready, _, _ = select.select([fd], [], [], cls._ESCAPE_TIMEOUT)
        if not ready:
            cls._push_pending("[")
            return "\x1b"
        sequence_key = sys.stdin.read(1)
        return f"{cls._ESCAPE_PREFIX}{sequence_key}"

    @classmethod
    def read(cls) -> str | bytes:
        """Read one key or one complete special-key sequence.

        Returns:
            str | bytes: Raw key or normalized special-key sequence.
        """
        key = cls._read_raw()
        # key = getch()
        if cls.IS_WINDOWS:
            if key in cls.SPECIAL_KEYS:
                # return getch()
                return cls._read_raw()
            return key
        if key == "\x1b":
            # next_key = getch()
            # if next_key == "[":
            #     return f"\x1b[{getch()}"
            # return key
            return cls._read_posix_escape_sequence()
        return key

    @classmethod
    def action(cls, key: str | bytes) -> KeyAction:
        """Translate a raw key into a logical action.

        Args:
            key (str | bytes): Raw key or normalized key sequence.

        Returns:
            KeyAction: Logical action represented by the key.
        """
        return cls._ACTIONS.get(key, KeyAction.UNKNOWN)

    @classmethod
    def read_action(cls) -> KeyAction:
        """Read one key and translate it into a logical action.

        Returns:
            KeyAction: Logical action represented by the pressed key.
        """
        return cls.action(cls.read())

    @classmethod
    def is_enter(cls, key: str | bytes) -> bool:
        """Return whether the key represents ``Enter``.

        Args:
            key (str | bytes): Key value to evaluate.

        Returns:
            bool: ``True`` when the key represents ``Enter``.
        """
        return key in (cls.ENTER, "\n", "\r", b"\n", b"\r")

    @classmethod
    def is_escape(cls, key: str | bytes) -> bool:
        """Return whether a key represents ``Escape``.

        Args:
            key (str | bytes): Key value to evaluate.

        Returns:
            bool: ``True`` when the key represents ``Escape``.
        """
        return key in (cls.ESC, "\x1b", b"\x1b")

    @classmethod
    def flush(cls) -> None:
        """Discard any pending buffered key presses."""
        cls._pending.clear()
        if cls.IS_WINDOWS:
            import msvcrt

            while msvcrt.kbhit():  # type: ignore[reportAttributeAccessIssue]
                msvcrt.getch()  # type: ignore[reportAttributeAccessIssue]
            return
        import termios

        try:
            fd = sys.stdin.fileno()
            if os.isatty(fd):
                termios.tcflush(fd, termios.TCIFLUSH)
        except (OSError, ValueError, termios.error):
            pass

    @classmethod
    @contextmanager
    def ignore_input(cls) -> Iterator[None]:
        """Suppress terminal echo during execution and flush buffered keys on exit."""
        if cls.IS_WINDOWS:
            try:
                yield
            finally:
                cls.flush()
            return
        import termios

        fd: int | None = None
        old_settings = None
        try:
            current_fd = sys.stdin.fileno()
            if os.isatty(current_fd):
                settings = termios.tcgetattr(current_fd)
                iflag, oflag, cflag, lflag, ispeed, ospeed, cc = settings
                if isinstance(lflag, int):
                    new_settings = [
                        iflag,
                        oflag,
                        cflag,
                        lflag & ~termios.ECHO,
                        ispeed,
                        ospeed,
                        cc,
                    ]
                    termios.tcsetattr(current_fd, termios.TCSADRAIN, new_settings)
                    fd = current_fd
                    old_settings = settings
        except (OSError, ValueError, termios.error):
            fd = None
            old_settings = None
        try:
            yield
        finally:
            if fd is not None and old_settings is not None:
                try:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
                except (OSError, ValueError, termios.error):
                    pass
            cls.flush()
