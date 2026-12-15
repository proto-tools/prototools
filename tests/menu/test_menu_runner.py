from unittest.mock import Mock, call

import pytest

from prototools.keyboard.base import KeyAction
from prototools.menu.runner import Runner


def make_menu(*, running=True, returned_value=None):
    menu = Mock()
    menu.is_running = running
    menu.returned_value = returned_value
    menu.render.return_value = "Option 1\nOption 2"
    menu.select.return_value = Mock(
        submenu=None, value=None, should_exit=False, should_back=False
    )
    return menu


def test_current_menu_raises_before_runner_starts():
    menu = make_menu()
    runner = Runner(menu)
    with pytest.raises(RuntimeError, match="has not been started"):
        _ = runner.current_menu


def test_current_menu_returns_top_menu_after_starting():
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    assert runner.current_menu is menu


def test_is_root_is_true_for_root_menu():
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    assert runner.is_root


def test_is_root_is_false_for_submenu():
    menu = make_menu()
    submenu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu, submenu]
    assert not runner.is_root


def test_open_submenu_sets_parent_resets_starts_and_pushes():
    menu = make_menu()
    submenu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    runner._open_submenu(submenu)
    submenu.set_parent.assert_called_once_with(menu)
    submenu.reset.assert_called_once()
    submenu.start.assert_called_once()
    assert runner.current_menu is submenu


def test_go_back_from_submenu_stops_submenu_and_starts_parent():
    menu = make_menu()
    submenu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu, submenu]
    runner._go_back()
    submenu.stop.assert_called_once()
    menu.start.assert_called_once()
    assert runner.current_menu is menu


def test_go_back_from_root_stops_root():
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    runner._go_back()
    menu.stop.assert_called_once()
    assert runner._menu_stack == [menu]


def test_exit_stops_all_active_menus_and_clears_stack():
    menu = make_menu()
    submenu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu, submenu]
    runner._exit()
    submenu.stop.assert_called_once()
    assert runner._menu_stack == []


def test_handle_action_up_moves_to_previous_item():
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    runner._handle_action(KeyAction.UP)
    menu.previous.assert_called_once()


def test_handle_action_down_moves_to_next_item():
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    runner._handle_action(KeyAction.DOWN)
    menu.next.assert_called_once()


def test_handle_action_escape_goes_back(monkeypatch):
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    go_back = Mock()
    monkeypatch.setattr(runner, "_go_back", go_back)
    runner._handle_action(KeyAction.ESC)
    go_back.assert_called_once()


def test_handle_action_enter_clears_screen_and_selects(monkeypatch):
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    clear_screen = Mock()
    handle_selection = Mock()
    monkeypatch.setattr("prototools.menu.runner.clear_screen", clear_screen)
    monkeypatch.setattr(runner, "_handle_selection", handle_selection)
    runner._handle_action(KeyAction.ENTER)
    clear_screen.assert_called_once()
    handle_selection.assert_called_once()


def test_handle_selection_opens_submenu(monkeypatch):
    menu = make_menu()
    submenu = make_menu()
    menu.select.return_value = Mock(
        submenu=submenu, value=None, should_exit=False, should_back=False
    )
    runner = Runner(menu)
    runner._menu_stack = [menu]
    open_submenu = Mock()
    monkeypatch.setattr(runner, "_open_submenu", open_submenu)
    runner._handle_selection()
    open_submenu.assert_called_once_with(submenu)


def test_handle_selection_prints_returned_value(monkeypatch):
    menu = make_menu()
    menu.select.return_value = Mock(
        submenu=None, value="hello", should_exit=False, should_back=False
    )
    runner = Runner(menu)
    runner._menu_stack = [menu]
    wait = Mock()
    monkeypatch.setattr(runner, "_wait_for_continue", wait)
    runner._handle_selection()
    wait.assert_called_once()


def test_handle_selection_exits_when_requested(monkeypatch):
    menu = make_menu()
    menu.select.return_value = Mock(
        submenu=None, value=None, should_exit=True, should_back=False
    )
    runner = Runner(menu)
    runner._menu_stack = [menu]
    exit_runner = Mock()
    monkeypatch.setattr(runner, "_exit", exit_runner)
    wait = Mock()
    monkeypatch.setattr(runner, "_wait_for_continue", wait)
    runner._handle_selection()
    exit_runner.assert_called_once()
    wait.assert_not_called()


def test_handle_selection_goes_back_when_requested(monkeypatch):
    menu = make_menu()
    menu.select.return_value = Mock(
        submenu=None, value=None, should_exit=False, should_back=True
    )
    runner = Runner(menu)
    runner._menu_stack = [menu]
    go_back = Mock()
    monkeypatch.setattr(runner, "_go_back", go_back)
    wait = Mock()
    monkeypatch.setattr(runner, "_wait_for_continue", wait)
    runner._handle_selection()
    go_back.assert_called_once()
    wait.assert_not_called()


def test_handle_selection_waits_after_normal_selection(monkeypatch):
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    wait = Mock()
    monkeypatch.setattr(runner, "_wait_for_continue", wait)
    runner._handle_selection()
    wait.assert_called_once()


def test_wait_for_continue_shows_and_hides_cursor(monkeypatch):
    menu = make_menu()
    runner = Runner(menu, read_action=lambda: KeyAction.ENTER)
    show_cursor = Mock()
    hide_cursor = Mock()
    monkeypatch.setattr("prototools.menu.runner.show_blinking_cursor", show_cursor)
    monkeypatch.setattr("prototools.menu.runner.hide_cursor", hide_cursor)
    runner._wait_for_continue()
    show_cursor.assert_called_once()
    hide_cursor.assert_called_once()


def test_wait_for_continue_hides_cursor_when_read_fails(monkeypatch):
    menu = make_menu()

    def raise_eof():
        raise EOFError

    runner = Runner(menu, read_action=raise_eof)
    hide_cursor = Mock()
    monkeypatch.setattr("prototools.menu.runner.show_blinking_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.hide_cursor", hide_cursor)
    with pytest.raises(EOFError):
        runner._wait_for_continue()
    hide_cursor.assert_called_once()


def test_render_menu_writes_rendered_lines(monkeypatch):
    menu = make_menu()
    menu.render.return_value = "Option 1\nOption 2\nOption 3"
    runner = Runner(menu)
    runner._menu_stack = [menu]
    clear_line = Mock()
    write = Mock()
    flush = Mock()
    monkeypatch.setattr("prototools.menu.runner.clear_current_line", clear_line)
    monkeypatch.setattr("prototools.menu.runner.write", write)
    monkeypatch.setattr("prototools.menu.runner.flush_screen", flush)
    runner._render_menu()
    assert runner._rendered_lines == 3
    assert write.call_args_list == [
        call("Option 1"),
        call("\n"),
        call("Option 2"),
        call("\n"),
        call("Option 3"),
    ]
    assert clear_line.call_count == 3
    flush.assert_called_once()


def test_render_menu_moves_to_previous_render_position(monkeypatch):
    menu = make_menu()
    menu.render.return_value = "A\nB"
    runner = Runner(menu)
    runner._menu_stack = [menu]
    runner._rendered_lines = 3
    cursor_up = Mock()
    monkeypatch.setattr("prototools.menu.runner.cursor_up", cursor_up)
    monkeypatch.setattr("prototools.menu.runner.cursor_line_start", Mock())
    monkeypatch.setattr("prototools.menu.runner.clear_current_line", Mock())
    monkeypatch.setattr("prototools.menu.runner.write", Mock())
    monkeypatch.setattr("prototools.menu.runner.flush_screen", Mock())
    runner._render_menu()
    assert cursor_up.call_args_list == [call(2), call(2)]
    assert runner._rendered_lines == 2


def test_refresh_screen_clears_resets_and_renders(monkeypatch):
    menu = make_menu()
    runner = Runner(menu)
    runner._menu_stack = [menu]
    runner._rendered_lines = 10
    clear_screen = Mock()
    render_menu = Mock()
    monkeypatch.setattr("prototools.menu.runner.clear_screen", clear_screen)
    monkeypatch.setattr(runner, "_render_menu", render_menu)
    runner._refresh_screen()
    clear_screen.assert_called_once()
    render_menu.assert_called_once()
    assert runner._rendered_lines == 0


def test_run_initializes_and_renders_menu(monkeypatch):
    menu = make_menu(returned_value="result")

    def stop():
        menu.is_running = False

    menu.stop.side_effect = stop
    monkeypatch.setattr("prototools.menu.runner.hide_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.show_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.restore_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.clear_screen", Mock())
    actions = iter([KeyAction.ESC])
    monkeypatch.setattr(
        "prototools.menu.runner.Keyboard.read_action", lambda: next(actions)
    )
    runner = Runner(menu)
    result = runner.run()
    menu.reset.assert_called_once()
    menu.start.assert_called_once()
    menu.stop.assert_called_once()
    assert result == "result"


def test_run_renders_after_navigation(monkeypatch):
    menu = make_menu()

    def stop():
        menu.is_running = False

    menu.stop.side_effect = stop
    actions = iter([KeyAction.DOWN, KeyAction.ESC])
    monkeypatch.setattr(
        "prototools.menu.runner.Keyboard.read_action", lambda: next(actions)
    )
    monkeypatch.setattr("prototools.menu.runner.hide_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.show_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.restore_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.clear_screen", Mock())
    runner = Runner(menu)
    render = Mock()
    monkeypatch.setattr(runner, "_render_menu", render)
    runner.run()
    menu.next.assert_called_once()
    assert render.call_count == 2


def test_run_refreshes_screen_after_non_navigation_action(monkeypatch):
    menu = make_menu()

    def stop():
        menu.is_running = False

    menu.stop.side_effect = stop
    actions = iter([KeyAction.ENTER, KeyAction.ENTER, KeyAction.ESC])
    monkeypatch.setattr(
        "prototools.menu.runner.Keyboard.read_action", lambda: next(actions)
    )
    monkeypatch.setattr("prototools.menu.runner.hide_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.show_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.restore_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.clear_screen", Mock())
    monkeypatch.setattr("builtins.input", lambda _: "")
    runner = Runner(menu)
    refresh = Mock()
    monkeypatch.setattr(runner, "_refresh_screen", refresh)
    runner.run()
    assert menu.select.called
    refresh.assert_called_once()


def test_run_handles_keyboard_interrupt(monkeypatch):
    menu = make_menu()
    monkeypatch.setattr(
        "prototools.menu.runner.Keyboard.read_action",
        Mock(side_effect=KeyboardInterrupt),
    )
    monkeypatch.setattr("prototools.menu.runner.hide_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.show_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.restore_cursor", Mock())
    monkeypatch.setattr("prototools.menu.runner.clear_screen", Mock())
    runner = Runner(menu)
    exit_runner = Mock()
    monkeypatch.setattr(runner, "_exit", exit_runner)
    runner.run()
    exit_runner.assert_called_once()
