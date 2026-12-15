from dataclasses import dataclass
from typing import Any
from unittest.mock import patch

import pytest

from prototools.utils.mvc import mvc_launcher, mvc_setup


@dataclass
class _FakeApp:
    model: Any
    view: Any
    name: str | None = None
    ran: bool = False

    def run(self) -> str:
        self.ran = True
        return f"app:{self.name or 'default'}"


class _DummyController:
    def __init__(self, model: Any, view: Any, *, name: str | None = None) -> None:
        self.app = _FakeApp(model=model, view=view, name=name)

    def __call__(self, model: Any, view: Any, *, name: str | None = None) -> _FakeApp:
        return _FakeApp(model=model, view=view, name=name)


def _pairs() -> tuple[tuple[Any, str], tuple[Any, str], tuple[Any, str]]:
    cli_pair = (_DummyController("cli_init", "cli_view"), "cli_view")
    gui_pair = (_DummyController("gui_init", "gui_view"), "gui_view")
    web_pair = (_DummyController("web_init", "web_view"), "web_view")
    return cli_pair, gui_pair, web_pair


def test_mvc_setup_selects_cli_and_gui():
    cli_pair, gui_pair, web_pair = _pairs()
    is_web_cli, ctrl_cli, view_cli = mvc_setup(
        "CLI", cli=cli_pair, gui=gui_pair, web=web_pair
    )
    assert is_web_cli is False
    assert ctrl_cli is cli_pair[0]
    assert view_cli == "cli_view"
    is_web_gui, ctrl_gui, view_gui = mvc_setup(
        "GUI", cli=cli_pair, gui=gui_pair, web=web_pair
    )
    assert is_web_gui is False
    assert ctrl_gui is gui_pair[0]
    assert view_gui == "gui_view"


def test_mvc_setup_selects_web_and_custom_mode_names():
    cli_pair, gui_pair, web_pair = _pairs()
    is_web, ctrl, view = mvc_setup(
        "custom_web",
        cli=cli_pair,
        gui=gui_pair,
        web=web_pair,
        web_name="custom_web",
    )
    assert is_web is True
    assert ctrl is web_pair[0]
    assert view == "web_view"


def test_mvc_setup_invalid_mode_raises_value_error():
    cli_pair, gui_pair, web_pair = _pairs()
    with pytest.raises(ValueError, match="UNKNOWN"):
        mvc_setup("UNKNOWN", cli=cli_pair, gui=gui_pair, web=web_pair)


def test_mvc_launcher_runs_cli_without_opening_browser():
    _, gui_pair, web_pair = _pairs()
    created: list[_FakeApp] = []

    def cli_controller(model: Any, view: Any) -> _FakeApp:
        app = _FakeApp(model=model, view=view)
        created.append(app)
        return app

    with patch("prototools.utils.mvc.webbrowser.open") as mock_open:
        result = mvc_launcher(
            "CLI",
            model={"state": 1},
            cli=(cli_controller, "cli_view"),
            gui=gui_pair,
            web=web_pair,
            name="IgnoredInCli",
        )
    assert result == "app:default"
    assert len(created) == 1
    assert created[0].model == {"state": 1}
    assert created[0].view == "cli_view"
    assert created[0].name is None
    assert created[0].ran is True
    mock_open.assert_not_called()


def test_mvc_launcher_runs_web_opens_url_and_passes_name():
    cli_pair, gui_pair, _ = _pairs()
    created: list[_FakeApp] = []

    def web_controller(model: Any, view: Any, *, name: str | None = None) -> _FakeApp:
        app = _FakeApp(model=model, view=view, name=name)
        created.append(app)
        return app

    with patch("prototools.utils.mvc.webbrowser.open") as mock_open:
        result = mvc_launcher(
            "WEB",
            model="model_obj",
            cli=cli_pair,
            gui=gui_pair,
            web=(web_controller, "web_view"),
            name="Portal",
            url="http://localhost:8000/",
        )
    assert result == "app:Portal"
    assert len(created) == 1
    assert created[0].name == "Portal"
    assert created[0].ran is True
    mock_open.assert_called_once_with("http://localhost:8000/")


def test_mvc_launcher_skips_browser_when_url_is_none():
    cli_pair, gui_pair, _ = _pairs()

    def web_controller(model: Any, view: Any, *, name: str | None = None) -> _FakeApp:
        return _FakeApp(model=model, view=view, name=name)

    with patch("prototools.utils.mvc.webbrowser.open") as mock_open:
        mvc_launcher(
            "WEB",
            model="m",
            cli=cli_pair,
            gui=gui_pair,
            web=(web_controller, "v"),
            url=None,
        )
    mock_open.assert_not_called()
