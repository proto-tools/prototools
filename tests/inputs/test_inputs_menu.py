from prototools.inputs.menu import menu_input


def test_menu_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "apple")
    assert menu_input(("apple", "banana")) == "apple"


def test_menu_input_numbers(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "1")
    assert menu_input(("apple", "banana"), numbers=True) == "apple"


def test_menu_input_second_number(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "2")
    assert menu_input(("apple", "banana"), numbers=True) == "banana"


def test_menu_input_letters(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "A")
    assert menu_input(("apple", "banana"), letters=True) == "apple"


def test_menu_input_second_letter(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "B")
    assert menu_input(("apple", "banana"), letters=True) == "banana"


def test_menu_input_number_is_rejected_without_numbers(monkeypatch):
    values = iter(["1", "apple"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert menu_input(("apple", "banana")) == "apple"


def test_menu_input_letter_is_rejected_without_letters(monkeypatch):
    values = iter(["A", "apple"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert menu_input(("apple", "banana")) == "apple"


def test_menu_input_prints_bullets(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda: "apple")
    menu_input(("apple", "banana"))
    output = capsys.readouterr().out
    assert "* apple" in output
    assert "* banana" in output


def test_menu_input_prints_numbers(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda: "1")
    menu_input(("apple", "banana"), numbers=True)
    output = capsys.readouterr().out
    assert "1. apple" in output
    assert "2. banana" in output


def test_menu_input_prints_letters(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda: "A")
    menu_input(("apple", "banana"), letters=True)
    output = capsys.readouterr().out
    assert "A. apple" in output
    assert "B. banana" in output
