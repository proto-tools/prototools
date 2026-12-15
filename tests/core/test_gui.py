import subprocess
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from prototools.core import gui


def test_escape_applescript():
    assert gui._escape_applescript('say "hi" \\ now') == 'say \\"hi\\" \\\\ now'


def test_messagebox_macos_success(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(gui, "_IS_WINDOWS", False)
    monkeypatch.setattr(gui, "_IS_MACOS", True)
    monkeypatch.setattr(gui.shutil, "which", lambda _cmd: "/usr/bin/osascript")
    with patch.object(
        gui.subprocess,
        "run",
        return_value=SimpleNamespace(returncode=0),
    ) as mock_run:
        result = gui.messagebox("Title", 'Hello "world"')
    assert result == 1
    mock_run.assert_called_once()
    args, kwargs = mock_run.call_args
    assert args[0][0] == "osascript"
    assert 'Hello \\"world\\"' in args[0][2]
    assert kwargs["timeout"] == gui._DIALOG_TIMEOUT


def test_messagebox_macos_cancelled_or_error(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(gui, "_IS_WINDOWS", False)
    monkeypatch.setattr(gui, "_IS_MACOS", True)
    monkeypatch.setattr(gui.shutil, "which", lambda _cmd: "/usr/bin/osascript")
    with patch.object(
        gui.subprocess,
        "run",
        side_effect=subprocess.SubprocessError("timed out"),
    ):
        assert gui.messagebox("Title", "Body") is None


def test_messagebox_linux_prefers_zenity(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(gui, "_IS_WINDOWS", False)
    monkeypatch.setattr(gui, "_IS_MACOS", False)
    monkeypatch.setattr(
        gui.shutil,
        "which",
        lambda cmd: f"/usr/bin/{cmd}" if cmd in {"zenity", "xmessage"} else None,
    )
    with patch.object(
        gui.subprocess,
        "run",
        return_value=SimpleNamespace(returncode=0),
    ) as mock_run:
        result = gui.messagebox(None, "Done")
    assert result == 1
    assert mock_run.call_args[0][0][0] == "zenity"
    assert "--title=ProtoTools" in mock_run.call_args[0][0]


def test_messagebox_linux_fallback_to_stderr(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
):
    monkeypatch.setattr(gui, "_IS_WINDOWS", False)
    monkeypatch.setattr(gui, "_IS_MACOS", False)
    monkeypatch.setattr(gui.shutil, "which", lambda _cmd: None)
    result = gui.messagebox("Alert", "No GUI tool", flags=1)
    captured = capsys.readouterr()
    assert result is None
    assert "[Alert] No GUI tool" in captured.err


def test_messagebox_windows_invokes_win32_callable(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(gui, "_IS_WINDOWS", True)
    monkeypatch.setattr(gui, "_IS_MACOS", False)
    monkeypatch.setattr(gui, "_WIN_API_AVAILABLE", True)

    def _fake_winfactory(spec: object, paramflags: object) -> object:
        assert isinstance(spec, tuple)
        assert spec[0] == "MessageBoxW"
        assert paramflags is not None

        def _invoke() -> int:
            return 6

        return _invoke

    monkeypatch.setattr(
        gui, "WINFUNCTYPE", lambda *_args, **_kwargs: _fake_winfactory, raising=False
    )
    monkeypatch.setattr(gui, "c_int", int, raising=False)
    monkeypatch.setattr(gui, "HWND", int, raising=False)
    monkeypatch.setattr(gui, "LPCWSTR", str, raising=False)
    monkeypatch.setattr(gui, "UINT", int, raising=False)
    monkeypatch.setattr(gui, "windll", SimpleNamespace(user32=object()), raising=False)
    assert gui.messagebox("WinTitle", "WinText", flags=4) == 6
