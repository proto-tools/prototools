from prototools.inputs.int import int_input


def test_int_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "42")
    assert int_input() == 42


def test_int_input_min(monkeypatch):
    values = iter(["3", "5"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert int_input(min=5) == 5


def test_int_input_max(monkeypatch):
    values = iter(["7", "5"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert int_input(max=5) == 5


def test_int_input_function(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "42")
    assert int_input(function=lambda value: int(value) + 1) == 43


def test_int_input_default(monkeypatch):
    values = iter(["invalid", "10"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert int_input(default=0, limit=1) == 0
