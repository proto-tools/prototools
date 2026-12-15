from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

from prototools.tui.models import Figure
from prototools.tui.screen import ScreenCanvas


@dataclass(slots=True)
class _Point(Figure):
    def get_pos(self) -> list[tuple[int, int]]:
        return [(self.x, self.y)]


@dataclass
class _RecordingScreen:
    width: int = 80
    height: int = 40
    calls: list[str] = field(default_factory=list)
    output: list[str] = field(default_factory=list)

    def clear(self) -> None:
        self.calls.append("clear")

    def flush(self) -> None:
        self.calls.append("flush")

    def printf(self, *args: Any) -> None:
        text = "".join(str(a) for a in args)
        self.output.append(text)
        self.calls.append(f"printf:{text}")

    def println(self, *args: Any) -> None:
        text = "".join(str(a) for a in args) + "\n"
        self.output.append(text)
        self.calls.append("println")

    def to_home(self) -> None:
        self.calls.append("to_home")

    def erase_to_line_end(self) -> None:
        self.calls.append("erase_to_line_end")

    def erase_to_end(self) -> None:
        self.calls.append("erase_to_end")

    def hide_cursor(self) -> None:
        self.calls.append("hide_cursor")

    def show_cursor(self) -> None:
        self.calls.append("show_cursor")

    def write_clear_lines(self, lines: Iterable[str], *, sep: str = "\n") -> None:
        for index, line in enumerate(lines):
            if index > 0:
                self.printf(sep)
            self.printf(line)
            self.erase_to_line_end()


class _FakeKeyboard:
    def __init__(self, keys: list[str | bytes]) -> None:
        self._keys = iter(keys)

    def read(self) -> str | bytes:
        return next(self._keys)

    @staticmethod
    def is_escape(key: str | bytes) -> bool:
        return key in ("\x1b", b"\x1b")

    @staticmethod
    def action(event: str | bytes) -> Any:
        return event


def test_screen_canvas_render_and_refresh_animated_vs_static():
    rec = _RecordingScreen(width=3, height=2)
    sc = ScreenCanvas(width=3, height=2, screen=rec)  # type: ignore[arg-type]
    pt = _Point(x=1, y=0)
    sc.add_figures([pt])
    frame = sc.render_frame()
    assert frame == "  *  \n     "
    sc.refresh(animate=True)
    assert "to_home" in rec.calls
    assert "erase_to_line_end" in rec.calls
    assert "erase_to_end" in rec.calls
    assert "flush" in rec.calls
    rec.calls.clear()
    sc.refresh(animate=False)
    assert "to_home" not in rec.calls
    assert "println" in rec.calls


def test_screen_canvas_keyboard_press_and_move_loop(monkeypatch):
    rec = _RecordingScreen(width=5, height=4)
    sc = ScreenCanvas(width=5, height=4, screen=rec)  # type: ignore[arg-type]
    pt = _Point(x=1, y=1)
    monkeypatch.setattr(
        "prototools.tui.screen.Keyboard.action", staticmethod(lambda ev: ev)
    )

    def _fake_arrow_movement(action: Any, move_fn: Callable[[int, int], None]) -> None:
        if action is not None:
            move_fn(1, 0)

    monkeypatch.setattr("prototools.tui.screen.arrow_movement", _fake_arrow_movement)
    hooks: list[str] = []
    sc.keyboard_press(
        pt, "RIGHT", on_refresh=lambda: hooks.append("refresh"), animate=False
    )
    assert pt.x == 2
    assert hooks == ["refresh"]
    fake_kb = _FakeKeyboard(["RIGHT", "q"])
    sc.move(
        pt,
        keyboard=fake_kb,  # type: ignore[arg-type]
        on_start=lambda: hooks.append("start"),
        on_end=lambda: hooks.append("end"),
        animate=True,
    )
    assert pt.x == 3
    assert "start" in hooks
    assert "end" in hooks
    assert "hide_cursor" in rec.calls
    assert "show_cursor" in rec.calls
