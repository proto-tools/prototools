from prototools.inputs.bool import bool_input


def test_bool_input_true(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "True")
    assert bool_input() is True


def test_bool_input_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "False")
    assert bool_input() is False


def test_bool_input_case_insensitive(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "true")
    assert bool_input() is True


def test_bool_input_sensitive(monkeypatch):
    values = iter(["true", "True"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert bool_input(sensitive=True) is True


def test_bool_input_custom_values(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "y")
    assert bool_input(true_value="y", false_value="n") is True


def test_bool_input_custom_false_value(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "n")
    assert bool_input(true_value="y", false_value="n") is False


def test_bool_input_invalid_then_valid(monkeypatch, capsys):
    values = iter(["maybe", "True"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert bool_input() is True
    assert "maybe" in capsys.readouterr().out


def test_bool_input_default(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "maybe")
    assert bool_input(default=False, limit=1) is False


def test_bool_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "TRUE")
    assert bool_input(function=str.lower) is True
