from prototools.inputs.choice import choice_input


def test_choice_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "apple")
    assert choice_input(("apple", "banana")) == "apple"


def test_choice_input_case_insensitive(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "APPLE")
    assert choice_input(("apple", "banana")) == "apple"


def test_choice_input_sensitive(monkeypatch):
    values = iter(["APPLE", "apple"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert choice_input(("apple", "banana"), sensitive=True) == "apple"


def test_choice_input_invalid_then_valid(monkeypatch, capsys):
    values = iter(["orange", "apple"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert choice_input(("apple", "banana")) == "apple"
    assert "orange" in capsys.readouterr().out


def test_choice_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "orange")
    assert choice_input(("apple", "banana"), default="apple", limit=1) == "apple"


def test_choice_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "APPLE")
    assert choice_input(("apple", "banana"), function=str.lower) == "apple"


def test_choice_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert choice_input(("apple", "banana"), blank=True) == ""
