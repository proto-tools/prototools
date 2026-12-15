from __future__ import annotations

import webbrowser
from collections.abc import Callable
from typing import Any

ControllerFactory = Callable[..., Any]
ViewType = Any
MvcPair = tuple[ControllerFactory, ViewType]


def mvc_setup(
    mode: str,
    cli: MvcPair,
    gui: MvcPair,
    web: MvcPair,
    *,
    web_name: str = "WEB",
    cli_name: str = "CLI",
    gui_name: str = "GUI",
) -> tuple[bool, ControllerFactory, ViewType]:
    """Select the controller and view pair for the requested mode.

    Args:
        mode (str): Target execution mode.
        cli (MvcPair): ``(controller_factory, view)`` pair for CLI mode.
        gui (MvcPair): ``(controller_factory, view)`` pair for GUI mode.
        web (MvcPair): ``(controller_factory, view)`` pair for web mode.
        web_name (str): Mode identifier for web mode. Defaults to ``"WEB"``.
        cli_name (str): Mode identifier for CLI mode. Defaults to ``"CLI"``.
        gui_name (str): Mode identifier for GUI mode. Defaults to ``"GUI"``.

    Returns:
        tuple[bool, ControllerFactory, ViewType]: A tuple of
        ``(is_web, controller_factory, view)``.

    Raises:
        ValueError: If ``mode`` does not match any configured mode name.
    """
    if mode == web_name:
        controller, view = web
        return True, controller, view
    if mode == cli_name:
        controller, view = cli
        return False, controller, view
    if mode == gui_name:
        controller, view = gui
        return False, controller, view

    raise ValueError(f"Unsupported MVC mode: {mode!r}")


def mvc_launcher(
    mode: str,
    model: Any,
    cli: MvcPair,
    gui: MvcPair,
    web: MvcPair,
    *,
    name: str | None = None,
    url: str | None = "http://127.0.0.1:5000/",
    web_name: str = "WEB",
    cli_name: str = "CLI",
    gui_name: str = "GUI",
) -> Any:
    """Instantiate and run the MVC application for the selected mode.

    Args:
        mode (str): Target execution mode.
        model (Any): Application model passed to the controller.
        cli (MvcPair): ``(controller_factory, view)`` pair for CLI mode.
        gui (MvcPair): ``(controller_factory, view)`` pair for GUI mode.
        web (MvcPair): ``(controller_factory, view)`` pair for web mode.
        name (str | None): Optional application name forwarded when in
            web mode. Defaults to ``None``.
        url (str | None): Optional URL opened in the browser when in web
            mode. Defaults to ``"http://127.0.0.1:5000/"``.
        web_name (str): Mode identifier for web mode. Defaults to ``"WEB"``.
        cli_name (str): Mode identifier for CLI mode. Defaults to ``"CLI"``.
        gui_name (str): Mode identifier for GUI mode. Defaults to ``"GUI"``.

    Returns:
        Any: Return value of ``app.run()``.

    Raises:
        ValueError: If ``mode`` does not match any configured mode name.
    """
    is_web, controller, view = mvc_setup(
        mode=mode,
        cli=cli,
        gui=gui,
        web=web,
        web_name=web_name,
        cli_name=cli_name,
        gui_name=gui_name,
    )

    if is_web:
        if url:
            webbrowser.open(url)
        app = controller(model, view, name=name)
    else:
        app = controller(model, view)

    return app.run()
