import pytest

from prototools.core.constants import HEIGHT, WIDTH
from prototools.core.screen import Screen


def test_screen_init_defaults_and_custom_dimensions() -> None:
    default_screen = Screen()
    assert default_screen.width == WIDTH
    assert default_screen.height == HEIGHT
    custom_screen = Screen(width=100, height=30)
    assert custom_screen.width == 100
    assert custom_screen.height == 30


def test_screen_printf_println_and_flush(capsys: pytest.CaptureFixture[str]) -> None:
    screen = Screen()
    screen.printf("hola", " ", 123)
    screen.flush()
    assert capsys.readouterr().out == "hola 123"
    screen.println("linea", 1)
    assert capsys.readouterr().out == "linea1\n"


def test_screen_cursor_and_erase_sequences(capsys: pytest.CaptureFixture[str]) -> None:
    screen = Screen()
    screen.to_home()
    assert capsys.readouterr().out == "\033[H"
    screen.erase_to_line_end()
    assert capsys.readouterr().out == "\033[K"
    screen.erase_to_end()
    assert capsys.readouterr().out == "\033[J"
    screen.hide_cursor()
    assert capsys.readouterr().out == "\033[?25l"
    screen.show_cursor()
    assert capsys.readouterr().out == "\033[?25h"


def test_screen_write_clear_lines(capsys: pytest.CaptureFixture[str]) -> None:
    screen = Screen()
    screen.write_clear_lines(["uno", "dos", "tres"])
    assert capsys.readouterr().out == "uno\033[K\ndos\033[K\ntres\033[K"
    screen.write_clear_lines(["a", "b"], sep="|")
    assert capsys.readouterr().out == "a\033[K|b\033[K"
    screen.write_clear_lines([])
    assert capsys.readouterr().out == ""


def test_screen_clear_calls_os_system(monkeypatch: pytest.MonkeyPatch) -> None:
    commands: list[str] = []

    def _fake_system(cmd: str) -> int:
        commands.append(cmd)
        return 0

    monkeypatch.setattr("prototools.core.screen.os.system", _fake_system)
    monkeypatch.setattr("prototools.core.screen.os.name", "posix")
    Screen.clear()
    assert commands == ["clear"]
    monkeypatch.setattr("prototools.core.screen.os.name", "nt")
    Screen.clear()
    assert commands == ["clear", "cls"]


def test_screen_input(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda prompt="": f"resp:{prompt}")
    screen = Screen()
    assert screen.input("> ") == "resp:> "
    assert screen.input() == "resp:"
