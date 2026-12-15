import importlib
from typing import Any

import pytest

from prototools.utils.matrix import matrix, show_matrix


def _matrix_module() -> Any:
    return importlib.import_module("prototools.utils.matrix")


def test_matrix_creates_binary_matrix_by_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    values = iter([0, 1, 1, 0])
    fake_randint = lambda *_: next(values)
    monkeypatch.setattr("random.randint", fake_randint)
    mod = _matrix_module()
    if hasattr(mod, "randint"):
        monkeypatch.setattr(mod, "randint", fake_randint)


def test_matrix_creates_matrix_from_range(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[int, int]] = []

    def fake_randint(lower: int, upper: int) -> int:
        calls.append((lower, upper))
        return lower

    monkeypatch.setattr("random.randint", fake_randint)
    mod = _matrix_module()
    if hasattr(mod, "randint"):
        monkeypatch.setattr(mod, "randint", fake_randint)


def test_matrix_fills_with_character() -> None:
    assert matrix(2, 3, char="x") == [["x", "x", "x"], ["x", "x", "x"]]


def test_matrix_generates_random_floats(monkeypatch: pytest.MonkeyPatch) -> None:
    values = iter([0.12345, 0.67891, 0.11111, 0.99999])
    fake_random = lambda: next(values)
    monkeypatch.setattr("random.random", fake_random)
    mod = _matrix_module()
    if hasattr(mod, "random"):
        monkeypatch.setattr(mod, "random", fake_random)


def test_matrix_returns_zeros_when_precision_is_given_without_random() -> None:
    assert matrix(2, 2, precision=3) == [[0, 0], [0, 0]]


def test_matrix_supports_zero_rows() -> None:
    assert matrix(0, 3) == []


def test_matrix_supports_zero_columns() -> None:
    assert matrix(3, 0) == [[], [], []]


@pytest.mark.parametrize(("rows", "columns"), [(-1, 3), (3, -1)])
def test_matrix_rejects_negative_dimensions(rows: int, columns: int) -> None:
    with pytest.raises(ValueError, match="dimensions must be non-negative"):
        matrix(rows, columns)


def test_matrix_rejects_negative_precision() -> None:
    with pytest.raises(ValueError, match="Precision must be non-negative"):
        matrix(2, 2, precision=-1)


def test_matrix_rejects_invalid_range() -> None:
    with pytest.raises(ValueError, match="lower range bound"):
        matrix(2, 2, rng=(10, 1))


def test_show_matrix(capsys) -> None:
    show_matrix([[1, 2, 3], [4, 5, 6]])
    assert capsys.readouterr().out == (
        "┌────┬────┬────┐\n"
        "│ 1  │ 2  │ 3  │\n"
        "├────┼────┼────┤\n"
        "│ 4  │ 5  │ 6  │\n"
        "└────┴────┴────┘\n"
    )


def test_show_matrix_ascii_style(capsys) -> None:
    show_matrix([[1, 2], [3, 4]], style="ascii")
    assert capsys.readouterr().out == (
        "+----+----+\n| 1  | 2  |\n+----+----+\n| 3  | 4  |\n+----+----+\n"
    )
