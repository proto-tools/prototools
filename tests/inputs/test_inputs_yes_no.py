from prototools.inputs.yes_no import yes_no_input


def test_yes_no_input_yes(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "yes")
    assert yes_no_input() == "yes"


def test_yes_no_input_no(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "no")
    assert yes_no_input() == "no"


def test_yes_no_input_case_insensitive(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "YES")
    assert yes_no_input() == "yes"


def test_yes_no_input_sensitive(monkeypatch):
    values = iter(["YES", "yes"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert yes_no_input(sensitive=True) == "yes"


def test_yes_no_input_custom_values(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "y")
    assert yes_no_input(yes_value="y", no_value="n") == "y"


def test_yes_no_input_invalid_then_valid(monkeypatch, capsys):
    values = iter(["maybe", "yes"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert yes_no_input() == "yes"
    assert "maybe" in capsys.readouterr().out


def test_yes_no_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "maybe")
    assert yes_no_input(default="no", limit=1) == "no"


def test_yes_no_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "YES")
    assert yes_no_input(function=str.lower) == "yes"


def test_yes_no_input_blank(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "")
    assert yes_no_input(blank=True) == ""
