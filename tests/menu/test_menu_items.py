from typing import Any

import pytest

from prototools.menu.items import (
    BackItem,
    ExitItem,
    FunctionItem,
    Item,
    ItemResult,
    SubmenuItem,
)


def test_item():
    item = Item("Accounts")
    assert item.text == "Accounts"
    assert str(item) == "Accounts"
    result = item.execute()
    assert isinstance(result, ItemResult)
    assert result.value is None
    assert result.should_exit is False


def test_item_rejects_non_string_text():
    with pytest.raises(TypeError, match="item text must be a string"):
        Item(123)  # type: ignore[arg-type]


def test_function_item():
    item = FunctionItem("Add", lambda a, b: a + b, args=(2, 3))
    result = item.execute()
    assert isinstance(result, ItemResult)
    assert result.value == 5
    assert result.should_exit is False


def test_function_item_kwargs():
    item = FunctionItem("Create", lambda *, admin: admin, kwargs={"admin": True})
    result = item.execute()
    assert result.value is True


def test_function_item_rejects_non_callable():
    with pytest.raises(TypeError, match="function must be callable"):
        FunctionItem("Test", "not callable")  # type: ignore[arg-type]


def test_function_item_rejects_non_tuple_args():
    with pytest.raises(TypeError, match="args must be a tuple"):
        FunctionItem("Test", lambda: None, args=[1, 2])  # type: ignore[arg-type]


def test_function_item_rejects_non_dict_kwargs():
    with pytest.raises(TypeError, match="kwargs must be a dictionary"):
        FunctionItem("Test", lambda: None, kwargs=[("value", 1)])  # type: ignore[arg-type]


def test_submenu_item_callable_must_return_menu():
    item = SubmenuItem("Settings", lambda: object())  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="submenu factory must return a 'Menu'"):
        item.execute()


def test_submenu_item():
    class DummyMenu:
        def run(self) -> Any:
            return "settings_value"

    submenu = DummyMenu()
    item = SubmenuItem("Settings", submenu)  # type: ignore[arg-type]
    result = item.execute()
    assert isinstance(result, ItemResult)
    assert result.submenu is submenu
    assert result.value is None
    assert result.should_exit is False
    assert result.should_back is False


def test_submenu_item_callable():
    class DummyMenu:
        def run(self) -> str:
            return "dynamic"

    submenu = DummyMenu()
    item = SubmenuItem("Settings", lambda: submenu)  # type: ignore[arg-type]
    result = item.execute()
    assert isinstance(result, ItemResult)
    assert result.submenu is submenu
    assert result.value is None
    assert result.should_exit is False
    assert result.should_back is False


def test_submenu_item_submenu_property():
    class DummyMenu:
        def run(self) -> str:
            return "settings"

    submenu = DummyMenu()
    item = SubmenuItem("Settings", submenu)  # type: ignore[arg-type]
    assert item.submenu is submenu


def test_submenu_item_submenu_property_callable():
    class DummyMenu:
        def run(self) -> str:
            return "settings"

    submenu = DummyMenu()
    item = SubmenuItem("Settings", lambda: submenu)  # type: ignore[arg-type]
    assert item.submenu is submenu


def test_submenu_item_rejects_invalid_submenu():
    with pytest.raises(TypeError, match="submenu must be a 'Menu' or a callable"):
        SubmenuItem("Settings", object())  # type: ignore[arg-type]


def test_exit_item():
    item = ExitItem()
    assert item.text == "Exit"
    result = item.execute()
    assert isinstance(result, ItemResult)
    assert result.should_exit is True
    assert result.value is None


def test_back_item():
    item = BackItem()
    assert item.text == "Back"
    result = item.execute()
    assert isinstance(result, ItemResult)
    assert result.value is None
    assert result.should_exit is False
    assert result.should_back is True
    assert result.submenu is None


def test_exit_item_custom_text():
    item = ExitItem("Quit")
    assert item.text == "Quit"


def test_back_item_custom_text():
    item = BackItem("Previous")
    assert item.text == "Previous"
