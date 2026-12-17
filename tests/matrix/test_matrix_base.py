from typing import Any

import pytest

from prototools.matrix import arange, matrix
from prototools.matrix import base as matrix_base


def test_matrix_creates_binary_matrix_by_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    values = iter([0, 1, 1, 0])

    def fake_randint(*_: Any) -> int:
        return next(values)

    monkeypatch.setattr("random.randint", fake_randint)
    monkeypatch.setattr(matrix_base, "randint", fake_randint, raising=False)
    assert matrix(2, 2) == [[0, 1], [1, 0]]


def test_matrix_creates_matrix_from_range(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[int, int]] = []

    def fake_randint(lower: int, upper: int) -> int:
        calls.append((lower, upper))
        return lower

    monkeypatch.setattr("random.randint", fake_randint)
    monkeypatch.setattr(matrix_base, "randint", fake_randint, raising=False)
    result = matrix(2, 2, rng=(2, 5))
    assert result == [[2, 2], [2, 2]]
    assert calls == [(2, 5), (2, 5), (2, 5), (2, 5)]


def test_matrix_fills_with_character() -> None:
    assert matrix(2, 3, char="x") == [["x", "x", "x"], ["x", "x", "x"]]


def test_matrix_generates_random_floats(monkeypatch: pytest.MonkeyPatch) -> None:
    values = iter([0.12345, 0.67891, 0.11111, 0.99999])

    def fake_random() -> float:
        return next(values)

    monkeypatch.setattr("random.random", fake_random)
    monkeypatch.setattr(matrix_base, "random", fake_random, raising=False)
    result = matrix(2, 2, precision=2, rnd=True)
    assert result == [[0.12, 0.68], [0.11, 1.0]]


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


def test_arange_default_3x3() -> None:
    assert arange(3, 3) == [[1, 2, 3], [4, 5, 6], [7, 8, 9]]


def test_arange_custom_start_and_step() -> None:
    assert arange(2, 3, start=0, step=2) == [[0, 2, 4], [6, 8, 10]]


def test_arange_zero_rows_and_zero_cols() -> None:
    assert arange(0, 3) == []
    assert arange(3, 0) == [[], [], []]


@pytest.mark.parametrize(("rows", "cols"), [(-1, 3), (3, -1)])
def test_arange_rejects_negative_dimensions(rows: int, cols: int) -> None:
    with pytest.raises(ValueError, match="non-negative"):
        arange(rows, cols)


def test_arange_rejects_zero_step() -> None:
    with pytest.raises(ValueError, match="Step must not be zero"):
        arange(2, 2, step=0)
