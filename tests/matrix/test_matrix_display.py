import pytest

from prototools.matrix import show_matrix


def test_show_matrix(capsys: pytest.CaptureFixture[str]) -> None:
    show_matrix([[1, 2, 3], [4, 5, 6]])
    assert capsys.readouterr().out == (
        "┌────┬────┬────┐\n"
        "│ 1  │ 2  │ 3  │\n"
        "├────┼────┼────┤\n"
        "│ 4  │ 5  │ 6  │\n"
        "└────┴────┴────┘\n"
    )


def test_show_matrix_ascii_style(capsys: pytest.CaptureFixture[str]) -> None:
    show_matrix([[1, 2], [3, 4]], style="ascii")
    assert capsys.readouterr().out == (
        "+----+----+\n| 1  | 2  |\n+----+----+\n| 3  | 4  |\n+----+----+\n"
    )
