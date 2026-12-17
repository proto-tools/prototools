import pytest

from prototools.matrix import (
    anti_transpose,
    arange,
    flip_horizontal,
    flip_vertical,
    roll_cols,
    roll_rows,
    rotate_90_ccw,
    rotate_90_cw,
    rotate_180,
    spiral_order,
    to_column,
    to_row,
    to_spiral,
    to_spiral_ccw,
    transpose,
    zigzag,
)


def _sample_3x3() -> list[list[int]]:
    return [
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
    ]


@pytest.mark.parametrize(
    "empty_matrix",
    [
        [],
        [[]],
    ],
)
def test_empty_matrices_return_empty_list(empty_matrix: list[list[int]]) -> None:
    assert flip_vertical(empty_matrix) == []
    assert flip_horizontal(empty_matrix) == []
    assert transpose(empty_matrix) == []
    assert rotate_90_cw(empty_matrix) == []
    assert rotate_90_ccw(empty_matrix) == []
    assert rotate_180(empty_matrix) == []
    assert anti_transpose(empty_matrix) == []
    assert to_column(empty_matrix) == []
    assert to_row(empty_matrix) == []
    assert roll_rows(empty_matrix) == []
    assert roll_cols(empty_matrix) == []
    assert zigzag(empty_matrix) == []
    assert spiral_order(empty_matrix) == []
    assert to_spiral(empty_matrix) == []
    assert to_spiral_ccw(empty_matrix) == []


def test_transformations_match_reference_expressions_on_arange() -> None:
    xs = arange(3, 3)

    assert flip_vertical(xs) == list(reversed(xs))
    assert transpose(xs) == list(map(list, zip(*xs)))
    assert rotate_90_cw(xs) == [list(r) for r in zip(*xs[::-1])]
    assert rotate_90_ccw(xs) == [list(r) for r in zip(*xs)][::-1]
    assert rotate_180(xs) == [r[::-1] for r in xs[::-1]]
    assert flip_horizontal(xs) == [r[::-1] for r in xs]
    assert anti_transpose(xs) == [list(r)[::-1] for r in zip(*xs)][::-1]
    assert to_column(xs) == [[x] for r in xs for x in r]
    assert to_row(xs) == [[x for r in xs for x in r]]
    assert roll_rows(xs) == xs[-1:] + xs[:-1]
    assert roll_cols(xs) == [r[-1:] + r[:-1] for r in xs]
    assert zigzag(xs) == [r[::-1] if i % 2 else r for i, r in enumerate(xs)]


def test_rectangular_rotations_and_transposes() -> None:
    rect = [
        [1, 2, 3],
        [4, 5, 6],
    ]

    assert transpose(rect) == [
        [1, 4],
        [2, 5],
        [3, 6],
    ]
    assert rotate_90_cw(rect) == [
        [4, 1],
        [5, 2],
        [6, 3],
    ]
    assert rotate_90_ccw(rect) == [
        [3, 6],
        [2, 5],
        [1, 4],
    ]


@pytest.mark.parametrize(
    ("shift", "expected"),
    [
        (0, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
        (1, [[7, 8, 9], [1, 2, 3], [4, 5, 6]]),
        (-1, [[4, 5, 6], [7, 8, 9], [1, 2, 3]]),
        (3, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
    ],
)
def test_roll_rows(shift: int, expected: list[list[int]]) -> None:
    assert roll_rows(_sample_3x3(), shift=shift) == expected


@pytest.mark.parametrize(
    ("shift", "expected"),
    [
        (0, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
        (1, [[3, 1, 2], [6, 4, 5], [9, 7, 8]]),
        (-1, [[2, 3, 1], [5, 6, 4], [8, 9, 7]]),
        (3, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
    ],
)
def test_roll_cols(shift: int, expected: list[list[int]]) -> None:
    assert roll_cols(_sample_3x3(), shift=shift) == expected


def test_spiral_transformations() -> None:
    matrix_data = _sample_3x3()

    assert spiral_order(matrix_data) == [
        [1, 2, 3],
        [6, 9, 8],
        [7, 4, 5],
    ]
    assert spiral_order(matrix_data, width=4) == [
        [1, 2, 3, 6],
        [9, 8, 7, 4],
        [5],
    ]
    assert to_spiral(matrix_data) == [
        [1, 2, 3],
        [8, 9, 4],
        [7, 6, 5],
    ]
    assert to_spiral_ccw(matrix_data) == [
        [1, 8, 7],
        [2, 9, 6],
        [3, 4, 5],
    ]


@pytest.mark.parametrize("invalid_width", [0, -1, -5])
def test_spiral_order_invalid_width_raises_value_error(invalid_width: int) -> None:
    with pytest.raises(ValueError, match="'width' must be at least 1"):
        spiral_order(_sample_3x3(), width=invalid_width)


def test_transformations_do_not_mutate_input() -> None:
    original = _sample_3x3()
    snapshot = [row[:] for row in original]

    _ = flip_vertical(original)
    _ = flip_horizontal(original)
    _ = transpose(original)
    _ = rotate_90_cw(original)
    _ = rotate_90_ccw(original)
    _ = rotate_180(original)
    _ = anti_transpose(original)
    _ = to_column(original)
    _ = to_row(original)
    _ = roll_rows(original, shift=1)
    _ = roll_cols(original, shift=1)
    _ = zigzag(original)
    _ = spiral_order(original)
    _ = to_spiral(original)
    _ = to_spiral_ccw(original)

    assert original == snapshot
