import pytest

from prototools.utils.data import calculate_column_widths, normalize_table_data


def test_normalize_dict():
    headers, rows = normalize_table_data({"Alice": 20, "Bob": 30})
    assert headers is None
    assert rows == [["Alice", 20], ["Bob", 30]]
    headers, rows = normalize_table_data({"a": 1, "b": 2})
    assert headers is None
    assert rows == [["a", 1], ["b", 2]]


def test_normalize_list_of_dicts():
    headers, rows = normalize_table_data(
        [{"name": "Alice", "age": 20}, {"name": "Bob", "age": 30}]
    )
    assert headers == ["name", "age"]
    assert rows == [["Alice", 20], ["Bob", 30]]


def test_normalize_rows():
    headers, rows = normalize_table_data([["Alice", 20], ["Bob", 30]])
    assert headers is None
    assert rows == [["Alice", 20], ["Bob", 30]]


def test_normalize_empty_list():
    headers, rows = normalize_table_data([])
    assert headers is None
    assert rows == []


def test_normalize_preserves_dict_order():
    headers, _ = normalize_table_data([{"name": "Alice", "age": 20, "active": True}])
    assert headers == ["name", "age", "active"]


def test_calculate_column_widths():
    rows = [["Alice", 20], ["Bob", 300]]
    assert calculate_column_widths(rows) == [5, 3]


def test_headers_define_column_width():
    rows = [["Alice", 20], ["Bob", 30]]
    headers = ["Username", "Age"]
    assert calculate_column_widths(rows, headers) == [8, 3]


def test_column_widths_use_string_representation():
    rows = [["Alice", True], ["Bob", False]]
    assert calculate_column_widths(rows) == [5, 5]


def test_column_width_ignores_ansi_sequences():
    rows = [["Alice", "\033[31mhello\033[0m"], ["Bob", "world"]]
    assert calculate_column_widths(rows) == [5, 5]


def test_rejects_rows_with_different_lengths():
    rows = [["Alice", 20], ["Bob"]]
    with pytest.raises(ValueError, match="same number of columns"):
        calculate_column_widths(rows)


def test_rejects_headers_with_wrong_number_of_columns():
    rows = [["Alice", 20], ["Bob", 30]]
    headers = ["Name"]
    with pytest.raises(ValueError, match="same number of columns"):
        calculate_column_widths(rows, headers)
