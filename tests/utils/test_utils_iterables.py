import warnings

import pytest

from prototools.utils.iterables import (
    chunker,
    flatten,
    grid,
    grouper,
    pairs,
    partition,
    tail,
)


def test_chunker() -> None:
    data = [1, 2, 3, 4, 5, 6, 7]
    result = list(chunker(data, 3))
    expected = [[1, 2, 3], [4, 5, 6], [7]]
    assert result == expected


def test_chunker_empty_sequence() -> None:
    assert list(chunker([], 3)) == []


def test_pairs() -> None:
    data = [1, 2, 3, 4]
    result = list(pairs(data))
    expected = [(1, 2), (2, 3), (3, 4)]
    assert result == expected


@pytest.mark.parametrize("items", [[], ["only_one"]])
def test_pairs_short_or_empty(items: list[object]) -> None:
    assert list(pairs(items)) == []


def test_tail() -> None:
    result = list(tail(3, "ABCDEFG"))
    expected = ["E", "F", "G"]
    assert result == expected


def test_tail_larger_than_iterable() -> None:
    assert list(tail(10, [1, 2])) == [1, 2]


def test_flatten() -> None:
    nested = [[0, 1], [2, 3], [], [4]]
    assert list(flatten(nested)) == [0, 1, 2, 3, 4]


def test_grouper_with_fillvalue() -> None:
    data = "ABCDEFG"
    result = list(grouper(data, 3, "x"))
    expected = [("A", "B", "C"), ("D", "E", "F"), ("G", "x", "x")]
    assert result == expected


def test_grouper_default_fillvalue() -> None:
    assert list(grouper([1, 2, 3, 4], 3)) == [(1, 2, 3), (4, None, None)]


def test_grouper_invalid_size_raises_value_error() -> None:
    with pytest.raises(ValueError, match="'n' must be at least 1"):
        grouper([1, 2, 3], 0)


def test_grouper_deprecated_int_first_arg() -> None:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = list(grouper(2, [10, 20, 30]))  # type: ignore[arg-type]
    assert any(w.category is DeprecationWarning for w in caught)
    assert result == [(10, 20), (30, None)]


def test_partition() -> None:
    falses, trues = partition(lambda x: x % 2 != 0, range(6))
    assert list(falses) == [0, 2, 4]
    assert list(trues) == [1, 3, 5]


def test_grid_default_reversed() -> None:
    assert grid(range(1, 10), 3) == [("7", "8", "9"), ("4", "5", "6"), ("1", "2", "3")]


def test_grid_custom_function_and_not_reversed() -> None:
    result = grid([1, 2, 3, 4], 2, function=lambda x: x * 10, reversed=False)
    assert result == [(10, 20), (30, 40)]


def test_grid_without_function() -> None:
    assert grid([1, 2, 3, 4], 2, function=None, reversed=False) == [(1, 2), (3, 4)]
