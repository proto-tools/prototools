from prototools.inputs.float import float_input


def test_float_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "3.14")
    assert float_input() == 3.14


def test_float_input_integer(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "3")
    assert float_input() == 3.0


def test_float_input_min(monkeypatch):
    values = iter(["1.5", "2.5"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert float_input(min=2.0) == 2.5


def test_float_input_max(monkeypatch):
    values = iter(["3.5", "2.5"])
    monkeypatch.setattr("builtins.input", lambda: next(values))
    assert float_input(max=3.0) == 2.5
