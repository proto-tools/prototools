import pytest

from prototools.models.rangedict import RangeDict


def test_rangedict_exact_key_lookup():
    table = RangeDict({"exact": "matched", (1, 5): "low"})
    assert table["exact"] == "matched"
    assert "exact" in table
    assert (1, 5) in table


def test_rangedict_inclusive_boundaries():
    table = RangeDict({(1, 4): "a", (5, 8): "b", (9, 12): "c"})
    assert table[1] == "a"
    assert table[4] == "a"
    assert table[5] == "b"
    assert table[8] == "b"
    assert table[9] == "c"
    assert table[12] == "c"


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        (-10, "below"),
        (-1, "below"),
        (0, "below"),
        (1, "mid"),
        (5, "mid"),
        (10, "mid"),
        (11, "above"),
        (20, "above"),
    ],
)
def test_rangedict_parametrized_ranges(query: int, expected: str):
    table = RangeDict({(-10, 0): "below", (1, 10): "mid", (11, 20): "above"})
    assert table[query] == expected


def test_rangedict_missing_key_raises_with_original_key():
    table = RangeDict({(1, 4): "a", (10, 20): "b"})
    with pytest.raises(KeyError, match="7"):
        _ = table[7]


def test_rangedict_get_and_contains():
    table = RangeDict({(1, 5): "small"})
    assert 3 in table
    assert 99 not in table
    assert table.get(3) == "small"
    assert table.get(99) is None
    assert table.get(99, "fallback") == "fallback"


def test_rangedict_ignores_malformed_or_non_comparable_tuples():
    table = RangeDict(
        {
            (1, 2, 3): "three-tuple",
            (1,): "one-tuple",
            ("a", "z"): "strings",
            (1, 5): "valid-int-range",
        }
    )
    assert table[3] == "valid-int-range"
    assert 3 in table
    assert table.get(3) == "valid-int-range"
    with pytest.raises(KeyError, match="99"):
        _ = table[99]
    assert 99 not in table
    assert table.get(99, "missing") == "missing"


def test_rangedict_first_matching_range_wins_on_overlap():
    table = RangeDict({(1, 10): "first", (5, 15): "second"})
    assert table[7] == "first"


def test_rangedict_init_from_iterable_and_kwargs():
    table = RangeDict([((1, 3), "low"), ((4, 6), "high")], extra="value")
    assert table[2] == "low"
    assert table[5] == "high"
    assert table["extra"] == "value"
