from __future__ import annotations

import os
import shutil
import subprocess
import sys
from typing import Any, Final

DEFAULT_CAPTION: Final[str] = "ProtoTools"
DEFAULT_TEXT: Final[str] = ""
DEFAULT_FLAGS: Final[int] = 0
_DIALOG_TIMEOUT: Final[float] = 30.0

_IS_WINDOWS: Final[bool] = os.name == "nt"
_IS_MACOS: Final[bool] = sys.platform == "darwin"

if _IS_WINDOWS:
    try:
        from ctypes import WINFUNCTYPE, c_int, windll
        from ctypes.wintypes import HWND, LPCWSTR, UINT
    except (ImportError, AttributeError):
        _WIN_API_AVAILABLE: bool = False
    else:
        _WIN_API_AVAILABLE = True
else:
    _WIN_API_AVAILABLE = False


def _escape_applescript(value: str) -> str:
    """Escape backslashes and double quotes for AppleScript strings.

    Args:
        value (str): Raw string inserted into an AppleScript literal.

    Returns:
        str: Escaped string safe for double-quoted AppleScript literals.
    """
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _messagebox_windows(caption: str, text: str, flags: int) -> int | None:
    """Display a native message box on Windows via ``MessageBoxW``.

    Args:
        caption (str): Dialog title text.
        text (str): Dialog message body.
        flags (int): Win32 ``MessageBox`` style flags.

    Returns:
        int | None: Button identifier returned by ``MessageBoxW``, or
        ``None`` when the Win32 API is unavailable.
    """
    if not _WIN_API_AVAILABLE:
        return None
    prototype = WINFUNCTYPE(c_int, HWND, LPCWSTR, LPCWSTR, UINT)  # type: ignore[reportUnboundVariable]
    paramflags: Any = (
        (1, "hwnd", 0),
        (1, "text", text),
        (1, "caption", caption),
        (1, "flags", flags),
    )
    message_box = prototype(("MessageBoxW", windll.user32), paramflags)  # type: ignore[reportUnboundVariable]
    return int(message_box())


def _messagebox_macos(caption: str, text: str) -> int | None:
    """Display a native dialog on macOS using ``osascript``.

    Args:
        caption (str): Dialog title text.
        text (str): Dialog message body.

    Returns:
        int | None: ``1`` when the dialog succeeds with exit code ``0``,
        otherwise ``None``.
    """
    if shutil.which("osascript") is None:
        return None
    safe_caption = _escape_applescript(caption)
    safe_text = _escape_applescript(text)
    script = (
        f'display dialog "{safe_text}" with title "{safe_caption}" '
        f'buttons {{"OK"}} default button "OK"'
    )
    try:
        completed = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            check=False,
            timeout=_DIALOG_TIMEOUT,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return 1 if completed.returncode == 0 else None


def _messagebox_linux(caption: str, text: str) -> int | None:
    """Display a dialog on Linux using ``zenity``, ``kdialog``, or ``xmessage``.

    Falls back to writing ``[caption] text`` to ``sys.stderr`` when no
    supported dialog utility is installed or succeeds.

    Args:
        caption (str): Dialog title text.
        text (str): Dialog message body.

    Returns:
        int | None: ``1`` when a dialog command exits with ``0``,
        otherwise ``None``.
    """
    candidates: list[list[str]] = []
    if shutil.which("zenity") is not None:
        candidates.append(["zenity", "--info", f"--title={caption}", f"--text={text}"])
    if shutil.which("kdialog") is not None:
        candidates.append(["kdialog", "--title", caption, "--msgbox", text])
    if shutil.which("xmessage") is not None:
        candidates.append(["xmessage", "-center", f"{caption}: {text}"])

    for cmd in candidates:
        try:
            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False,
                timeout=_DIALOG_TIMEOUT,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if completed.returncode == 0:
            return 1

    print(f"[{caption}] {text}", file=sys.stderr)
    return None


def messagebox(
    caption: str | None = None,
    text: str = DEFAULT_TEXT,
    flags: int = DEFAULT_FLAGS,
) -> int | None:
    """Display a message dialog across Windows, macOS, and Linux.

    Args:
        caption (str | None): Window title text. Defaults to
            ``"ProtoTools"`` when ``None``.
        text (str): Message body text. Defaults to ``""``.
        flags (int): Platform-specific flags (used by Win32
            ``MessageBoxW`` on Windows). Defaults to ``0``.

    Returns:
        int | None: Platform button or status code when a dialog succeeds,
        or ``None`` when cancelled, unsupported, or fallback-printed.

    Example:
        Script::

            from prototools.core.gui import messagebox

            result = messagebox("Info", "Task finished.")
            print(result)
    """
    resolved_caption = DEFAULT_CAPTION if caption is None else caption

    if _IS_WINDOWS:
        return _messagebox_windows(resolved_caption, text, flags)
    if _IS_MACOS:
        return _messagebox_macos(resolved_caption, text)
    return _messagebox_linux(resolved_caption, text)
