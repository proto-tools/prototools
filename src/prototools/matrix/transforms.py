from itertools import islice

type Matrix[T] = list[list[T]]


def _is_empty[T](matrix: Matrix[T]) -> bool:
    return not matrix or not matrix[0]


def flip_vertical[T](matrix: Matrix[T]) -> Matrix[T]:
    """Reverse the row order of a matrix."""
    if _is_empty(matrix):
        return []
    return [row[:] for row in reversed(matrix)]


def flip_horizontal[T](matrix: Matrix[T]) -> Matrix[T]:
    """Reverse the element order of each row in a matrix."""
    if _is_empty(matrix):
        return []
    return [row[::-1] for row in matrix]


def transpose[T](matrix: Matrix[T]) -> Matrix[T]:
    """Transpose a matrix across its main diagonal."""
    if _is_empty(matrix):
        return []
    return [list(col) for col in zip(*matrix)]


def rotate_90_cw[T](matrix: Matrix[T]) -> Matrix[T]:
    """Rotate a matrix 90 degrees clockwise."""
    if _is_empty(matrix):
        return []
    return [list(col) for col in zip(*matrix[::-1])]


def rotate_90_ccw[T](matrix: Matrix[T]) -> Matrix[T]:
    """Rotate a matrix 90 degrees counter-clockwise."""
    if _is_empty(matrix):
        return []
    return [list(col) for col in zip(*matrix)][::-1]


def rotate_180[T](matrix: Matrix[T]) -> Matrix[T]:
    """Rotate a matrix 180 degrees."""
    if _is_empty(matrix):
        return []
    return [row[::-1] for row in matrix[::-1]]


def anti_transpose[T](matrix: Matrix[T]) -> Matrix[T]:
    """Reflect a matrix across its anti-diagonal (secondary transpose)."""
    if _is_empty(matrix):
        return []
    return [list(col)[::-1] for col in zip(*matrix)][::-1]


def to_column[T](matrix: Matrix[T]) -> Matrix[T]:
    """Flatten a matrix into a single column of one-element rows."""
    if _is_empty(matrix):
        return []
    return [[item] for row in matrix for item in row]


def to_row[T](matrix: Matrix[T]) -> Matrix[T]:
    """Flatten a matrix into a single row."""
    if _is_empty(matrix):
        return []
    return [[item for row in matrix for item in row]]


def roll_rows[T](matrix: Matrix[T], shift: int = 1) -> Matrix[T]:
    """Shift matrix rows cyclically along the row axis."""
    if _is_empty(matrix):
        return []
    rows = len(matrix)
    offset = shift % rows
    if offset == 0:
        return [row[:] for row in matrix]
    return [row[:] for row in (matrix[-offset:] + matrix[:-offset])]


def roll_cols[T](matrix: Matrix[T], shift: int = 1) -> Matrix[T]:
    """Shift elements of each row cyclically along the column axis."""
    if _is_empty(matrix):
        return []
    cols = len(matrix[0])
    offset = shift % cols
    if offset == 0:
        return [row[:] for row in matrix]
    return [row[-offset:] + row[:-offset] for row in matrix]


def zigzag[T](matrix: Matrix[T]) -> Matrix[T]:
    """Alternate row direction on odd row indices (snake / boustrophedon order)."""
    if _is_empty(matrix):
        return []
    return [row[::-1] if idx % 2 else row[:] for idx, row in enumerate(matrix)]


def spiral_order[T](matrix: Matrix[T], width: int | None = None) -> Matrix[T]:
    """Extract elements in clockwise spiral order and reshape into rows."""
    if _is_empty(matrix):
        return []
    cols = len(matrix[0])
    target_cols = cols if width is None else width
    if target_cols < 1:
        raise ValueError("'width' must be at least 1")
    collected: list[T] = []
    working = [row[:] for row in matrix]
    while working:
        collected.extend(working.pop(0))
        if not working:
            break
        working = [list(col) for col in zip(*working)][::-1]
    iterator = iter(collected)
    total_rows = (len(collected) + target_cols - 1) // target_cols
    return [list(islice(iterator, target_cols)) for _ in range(total_rows)]


def to_spiral[T](matrix: Matrix[T]) -> Matrix[T]:
    """Arrange matrix elements into a clockwise spiral grid of the same shape."""
    if _is_empty(matrix):
        return []
    rows, cols = len(matrix), len(matrix[0])
    spiral_items = (val for row in matrix for val in row)
    result: list[list[T]] = [[matrix[0][0]] * cols for _ in range(rows)]
    top, bottom, left, right = 0, rows - 1, 0, cols - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            result[top][c] = next(spiral_items)
        top += 1
        for r in range(top, bottom + 1):
            result[r][right] = next(spiral_items)
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                result[bottom][c] = next(spiral_items)
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                result[r][left] = next(spiral_items)
            left += 1
    return result


def to_spiral_ccw[T](matrix: Matrix[T]) -> Matrix[T]:
    """Arrange matrix elements into a counter-clockwise spiral grid."""
    if _is_empty(matrix):
        return []
    rows, cols = len(matrix), len(matrix[0])
    spiral_items = (val for row in matrix for val in row)
    result: Matrix[T] = [[matrix[0][0]] * cols for _ in range(rows)]

    top, bottom, left, right = 0, rows - 1, 0, cols - 1
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1):
            result[r][left] = next(spiral_items)
        left += 1
        for c in range(left, right + 1):
            result[bottom][c] = next(spiral_items)
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                result[r][right] = next(spiral_items)
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                result[top][c] = next(spiral_items)
            top += 1
    return result
