from prototools.keyboard.base import Keyboard
from prototools.keyboard.navigation import NavigationAction
from prototools.menu import ExitItem, FunctionItem, Item, Menu


def test_move_next():
    menu = Menu(items=[Item("One"), Item("Two"), Item("Three")])
    menu.move(NavigationAction.NEXT)
    assert menu.current_index == 1


def test_move_previous_wraps():
    menu = Menu(items=[Item("One"), Item("Two"), Item("Three")])
    menu.move(NavigationAction.PREVIOUS)
    assert menu.current_index == 2


def test_move_next_wraps():
    menu = Menu(items=[Item("One"), Item("Two"), Item("Three")])
    menu._current_index = 2
    menu.move(NavigationAction.NEXT)
    assert menu.current_index == 0


def test_empty_menu():
    menu = Menu()
    menu.move(NavigationAction.NEXT)
    assert menu.current_index == 0
    assert menu.current_item is None


def test_selection_is_independent_from_current_position():
    menu = Menu(items=[Item("One"), Item("Two"), Item("Three")])
    menu.select(1)
    menu.next()
    assert menu.selected_index == 1
    assert menu.selected_item is menu.items[1]
    assert menu.current_index == 2


def test_menu_keyboard_flow(monkeypatch):
    actions = iter(["DOWN", "ENTER", "ENTER", "ESC"])
    monkeypatch.setattr(Keyboard, "read_action", lambda: next(actions))
    monkeypatch.setattr("builtins.input", lambda _: "")
    menu = Menu(
        items=[
            FunctionItem("First", lambda: "first"),
            FunctionItem("Second", lambda: "second"),
            ExitItem(),
        ],
    )
    assert menu.run() == "second"


def test_menu_custom_margin_and_padding():
    menu = Menu(
        title="Custom",
        margin=2,
        padding=(1, 4),
        items=[Item("One"), Item("Two")],
    )
    assert menu.composer.layout.margin.left == 2
    assert menu.composer.layout.margin.top == 2
    assert menu.composer.layout.margin.right == 2
    assert menu.composer.layout.margin.bottom == 2
    assert menu.composer.layout.padding.top == 1
    assert menu.composer.layout.padding.bottom == 1
    assert menu.composer.layout.padding.left == 4
    assert menu.composer.layout.padding.right == 4
