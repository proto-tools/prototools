import pytest

from prototools.components.table import Table
from prototools.utils.format import strip_ansi


def test_table_renders_headers_and_rows():
    table = Table(data=[["Name", "Age"], ["Alice", 30], ["Bob", 25]])
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert len(lines) == 6
    assert lines[0].startswith("┌")
    assert "Name" in lines[1]
    assert "Age" in lines[1]
    assert lines[2].startswith("├")
    assert "Alice" in lines[3]
    assert "30" in lines[3]
    assert "Bob" in lines[4]
    assert "25" in lines[4]
    assert lines[5].startswith("└")


def test_table_uses_first_row_as_headers():
    table = Table(data=[["Name", "Age"], ["Alice", 30], ["Bob", 25]])
    assert table.headers == ["Name", "Age"]
    assert table.rows == [["Alice", 30], ["Bob", 25]]


def test_table_explicit_headers_do_not_consume_first_row():
    table = Table(data=[["Alice", 30], ["Bob", 25]], headers=["Name", "Age"])
    assert table.headers == ["Name", "Age"]
    assert table.rows == [["Alice", 30], ["Bob", 25]]


def test_table_headless_does_not_consume_first_row():
    table = Table(data=[["Alice", 30], ["Bob", 25]], headless=True)
    assert table.headers is None
    assert table.rows == [["Alice", 30], ["Bob", 25]]


def test_table_headless_renders_without_header():
    table = Table(data=[["Alice", 30], ["Bob", 25]], headless=True)
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert len(lines) == 4
    assert lines[0].startswith("┌")
    assert "Alice" in lines[1]
    assert "30" in lines[1]
    assert "Bob" in lines[2]
    assert "25" in lines[2]
    assert lines[3].startswith("└")


def test_table_inner_adds_separators_between_rows():
    table = Table(data=[["Name", "Age"], ["Alice", 30], ["Bob", 25]], inner=True)
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert len(lines) == 7
    assert lines[0].startswith("┌")
    assert lines[1].startswith("│")
    assert lines[2].startswith("├")
    assert lines[3].startswith("│")
    assert lines[4].startswith("├")
    assert lines[5].startswith("│")
    assert lines[6].startswith("└")


def test_table_inner_does_not_add_separator_after_last_row():
    table = Table(data=[["Name", "Age"], ["Alice", 30], ["Bob", 25]], inner=True)
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert lines[-2].startswith("│")
    assert "Bob" in lines[-2]
    assert lines[-1].startswith("└")


def test_table_column_widths_include_headers():
    table = Table(data=[["A", "B"], ["Alice", 1]])
    assert table.column_widths == [5, 1]


def test_table_column_widths_include_rows():
    table = Table(data=[["Name", "Value"], ["A much longer value", 1]])
    assert table.column_widths[0] == len("A much longer value")
    assert table.column_widths[1] == len("Value")


def test_table_left_alignment():
    table = Table(data=[["Name"], ["A"]], align="left")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert lines[3].startswith("│")
    assert lines[3].index("A") < lines[3].rindex("│")


def test_table_right_alignment():
    table = Table(data=[["Name"], ["A"]], align="right")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert lines[3].startswith("│")
    assert lines[3].index("A") > 1


def test_table_center_alignment():
    table = Table(data=[["Name"], ["A"]], align="center")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    content = lines[3]
    assert content.startswith("│")
    assert content.endswith("│")
    assert " A " in content


def test_table_title():
    table = Table(data=[["Name", "Age"], ["Alice", 30]], title="Users")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert len(lines) == 7
    assert lines[0].startswith("┌")
    assert "Users" in lines[1]
    assert lines[2].startswith("├")
    assert "Name" in lines[3]
    assert "Age" in lines[3]
    assert lines[4].startswith("├")
    assert "Alice" in lines[5]
    assert lines[6].startswith("└")


def test_table_title_is_centered():
    table = Table(data=[["Name"], ["Alice"]], title="Users")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    title_line = lines[1]
    assert title_line.startswith("│")
    assert title_line.endswith("│")
    assert "Users" in title_line


def test_empty_table_does_not_render():
    table = Table([])
    assert table.to_str() == ""


def test_empty_table_with_headers_renders():
    table = Table(data=[], headers=["Name", "Age"])
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert len(lines) == 3
    assert lines[0].startswith("┌")
    assert "Name" in lines[1]
    assert "Age" in lines[1]
    assert lines[2].startswith("└")


def test_table_preserves_ansi_content():
    red = "\033[31mAlice\033[0m"
    table = Table(data=[["Name"], [red]])
    assert red in table.to_str()


def test_table_alignment_uses_visible_ansi_width():
    red = "\033[31mA\033[0m"
    table = Table(data=[["Name"], [red]], align="right")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert strip_ansi(lines[3]).endswith("│")
    assert "A" in strip_ansi(lines[3])


@pytest.mark.parametrize("border", ["ascii", "light", "heavy", "double"])
def test_table_supports_border_types(border):
    table = Table(data=[["Name"], ["Alice"]], border=border)
    output = table.to_str()
    assert output
    assert "Alice" in output


def test_table_uses_light_border_by_default():
    table = Table(data=[["Name"], ["Alice"]])
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert lines[0].startswith("┌")
    assert lines[0].endswith("┐")
    assert lines[-1].startswith("└")
    assert lines[-1].endswith("┘")


def test_table_ascii_border():
    table = Table(data=[["Name"], ["Alice"]], border="ascii")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert lines[0].startswith("+")
    assert lines[0].endswith("+")
    assert lines[-1].startswith("+")
    assert lines[-1].endswith("+")


def test_table_heavy_border():
    table = Table(data=[["Name"], ["Alice"]], border="heavy")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert lines[0].startswith("┏")
    assert lines[0].endswith("┓")
    assert lines[-1].startswith("┗")
    assert lines[-1].endswith("┛")


def test_table_double_border():
    table = Table(data=[["Name"], ["Alice"]], border="double")
    lines = [line.strip() for line in table.to_str().splitlines() if line.strip()]
    assert lines[0].startswith("╔")
    assert lines[0].endswith("╗")
    assert lines[-1].startswith("╚")
    assert lines[-1].endswith("╝")


def test_table_rejects_invalid_border():
    with pytest.raises((TypeError, ValueError)):
        Table(data=[["Name"], ["Alice"]], border="invalid")


def test_table_accepts_non_string_values():
    table = Table(
        data=[["Name", "Value"], ["Alice", 42], ["Bob", None], ["Carol", True]],
    )
    output = table.to_str()
    assert "Alice" in output
    assert "42" in output
    assert "None" in output
    assert "True" in output


def test_table_column_widths_returns_copy():
    table = Table(data=[["Name", "Age"], ["Alice", 30]])
    widths = table.column_widths
    widths[0] = 999
    assert table.column_widths[0] != 999


def test_table_headless_takes_precedence_over_headers():
    table = Table(
        data=[["Alice", 30], ["Bob", 25]], headers=["Name", "Age"], headless=True
    )
    assert table.headers is None
    assert table.rows == [["Alice", 30], ["Bob", 25]]


def test_table_explicit_headers_override_inferred_headers():
    table = Table(
        data=[{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}],
        headers=["Name", "Age"],
    )
    assert table.headers == ["Name", "Age"]
