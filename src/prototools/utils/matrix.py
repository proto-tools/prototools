from collections.abc import Callable, Sequence
from random import randint, random
from typing import Any

from ..core.constants import BORDER
from ..utils.format import ansi_length

Matrix = list[list[Any]]


def matrix(
    row: int,
    col: int,
    rng: tuple[int, int] | None = None,
    char: str | None = None,
    rnd: bool = False,
    precision: int | None = None,
) -> Matrix:
    """Generate a matrix of dimensions ``row x col`` with configurable
    value generation rules.

    Values are assigned according to the following precedence hierarchy:

    - ``rng``: Populates cells with random integers within the inclusive
        ``[lower, upper]`` range.
    - ``rnd=True``: Populates cells with random floating-point values
        rounded to ``precision``.
    - ``char``: Fills every cell uniformly with the specified string or
        object.
    - ``precision`` (without ``rnd``): Generates a matrix containing
        integer zeros (``0``).
    - Fallback: Generates a binary matrix containing random integers
        ``0`` and ``1``.

    Args:
        row (int): Number of rows. Must be non-negative.
        col (int): Number of columns. Must be non-negative.
        rng (tuple[int, int] | None, optional): Inclusive range
            ``(lower, upper)`` for random integers. Defaults to ``None``.
        char (str | None, optional): Constant value to fill all matrix
            cells. Defaults to ``None``.
        rnd (bool, optional): Whether to generate random floats via
            :func:`random.random`. Defaults to ``False``.
        precision (int | None, optional): Decimal places for floats or
            explicit zero generation. Defaults to ``None``.

    Returns:
        Matrix: A two-dimensional list representing the generated matrix.

    Raises:
        ValueError: If ``row``, ``col``, or ``precision`` is negative, or
        if the lower bound of ``rng`` exceeds the upper bound.

    Examples:
        >>> matrix(2, 2, rng=(1, 5))
        [[3, 1], [4, 2]]
        >>> matrix(1, 3, char="X")
        [['X', 'X', 'X']]
    """
    if row < 0 or col < 0:
        raise ValueError("Matrix dimensions must be non-negative.")
    if precision is not None and precision < 0:
        raise ValueError("Precision must be non-negative.")
    if rng is not None:
        lower, upper = rng
        if lower > upper:
            raise ValueError("The lower range bound must not exceed the upper bound.")
        return [[randint(lower, upper) for _ in range(col)] for _ in range(row)]
    if rnd:
        if precision is None:
            precision = 2
        return [[round(random(), precision) for _ in range(col)] for _ in range(row)]
    if char is not None:
        return [[char for _ in range(col)] for _ in range(row)]
    if precision is not None:
        return [[0 for _ in range(col)] for _ in range(row)]
    return [[randint(0, 1) for _ in range(col)] for _ in range(row)]


def _validate_matrix(matrix: Sequence[Sequence[Any]]) -> None:
    """Ensure all rows in the matrix contain an identical number of columns.

    Args:
        matrix (Sequence[Sequence[Any]]): The matrix to validate.

    Raises:
        ValueError: If row lengths are inconsistent.
    """
    if not matrix:
        return
    col = len(matrix[0])
    if any(len(row) != col for row in matrix):
        raise ValueError("All matrix rows must have the same number of columns.")


def _matrix_width(matrix: Sequence[Sequence[Any]], width: int) -> int:
    """Calculate the optimal cell width required to fit all elements.

    Accounts for ANSI escape sequences in formatted strings using
    :func:`ansi_length`.

    Args:
        matrix (Sequence[Sequence[Any]]): Target matrix.
        width (int): Minimum base user-defined width.

    Returns:
        int: Adjusted cell width including padding.
    """
    value_w = max((ansi_length(str(c)) for r in matrix for c in r), default=0)
    return max(width, value_w + 2)


def _get_border(style: str) -> dict[str, str]:
    """Retrieve mapping configuration characters for a specific border
    style.

    Args:
        style (str): Style identifier matching keys in :data:`BORDER`.

    Returns:
        dict[str, str]: Dictionary containing structural border segments.

    Raises:
        KeyError: If the style name does not exist.
    """
    try:
        return {part: styles[style] for part, styles in BORDER.items()}
    except KeyError as error:
        raise KeyError(f"Unknown matrix style: '{style}'.") from error


def _colorize(value: str, color: Callable[[str], str] | None) -> str:
    """Apply an optional ANSI color transformation function to a string.

    Args:
        value (str): Text string to format.
        color (Callable[[str], str] | None): Color mapping function.

    Returns:
        str: Colorized string or original text if no function is provided.
    """
    return color(value) if color is not None else value


def _horizontal_border(
    *, left: str, middle: str, right: str, horizontal: str, columns: int, width: int
) -> str:
    """Construct a horizontal border divider line for framed matrices.

    Args:
        left (str): Leftmost joint character.
        middle (str): Intersection or T-junction character between cells.
        right (str): Rightmost joint character.
        horizontal (str): Core character repeated across cell widths.
        columns (int): Total number of columns in the row.
        width (int): Target width per cell column.

    Returns:
        str: Formatted horizontal structural string.
    """
    if columns == 0:
        return f"{left}{right}"
    cell = horizontal * width
    return f"{left}{middle.join(cell for _ in range(columns))}{right}"


def _index_width(matrix: Sequence[Sequence[Any]], width: int) -> int:
    """Determine the column width needed to accommodate row index labels.

    Args:
        matrix (Sequence[Sequence[Any]]): Target matrix.
        width (int): Cell width constraint.

    Returns:
        int: Character count required for row index alignment.
    """
    last_positive = len(matrix) - 1
    last_negative = -len(matrix)
    return max(ansi_length(str(last_positive)), ansi_length(str(last_negative)), 1)


def _column_indexes(columns: int, *, negative: bool) -> range:
    """Generate numerical indices for column headers.

    Args:
        columns (int): Total count of columns.
        negative (bool): Whether to generate negative sequence indices.

    Returns:
        range: Index range sequence.
    """
    if negative:
        return range(-1, -columns - 1, -1)
    return range(columns)


def _print_column_indexes(
    columns: int, width: int, row_index_width: int, *, negative: bool
) -> None:
    """Print column header indexes aligned precisely above each matrix
    cell.

    Args:
        columns (int): Number of columns.
        width (int): Column cell width layout size.
        row_index_width (int): Horizontal clearance offset for row
            indexes.
        negative (bool): Flag indicating negative labeling layout.
    """
    indexes = _column_indexes(columns, negative=negative)
    prefix = " " * (row_index_width + 2)
    values = "".join(f"{index:^{width + 1}}" for index in indexes)
    print(prefix + values)


def _print_borderless(matrix: Sequence[Sequence[Any]], *, width: int, sep: int) -> None:
    """Render a matrix directly to stdout without boundary frames.

    Args:
        matrix (Sequence[Sequence[Any]]): Matrix content source.
        width (int): Uniform formatting cell width.
        sep (int): Spacing gap between adjacent elements.
    """
    separator = " " * sep
    for row in matrix:
        print(separator.join(f"{value:^{width}}" for value in row))


def _print_bordered(
    matrix: Sequence[Sequence[Any]],
    *,
    width: int,
    border: dict[str, str],
    color: Callable[[str], str] | None,
    index: bool,
    neg_index: bool,
) -> None:
    """Render a framed matrix with structural border connectors and optional
    indexes.

    Args:
        matrix (Sequence[Sequence[Any]]): Matrix content source.
        width (int): Layout width per element cell.
        border (dict[str, str]): Border design mapping dictionary.
        color (Callable[[str], str] | None): Optional border coloring
            function.
        index (bool): Toggle for zero-based row/column indexing.
        neg_index (bool): Toggle for negative indexing mode.
    """
    columns = len(matrix[0])
    border = {name: _colorize(value, color) for name, value in border.items()}
    show_index = index or neg_index
    row_index_width = _index_width(matrix, width) if show_index else 0
    if show_index:
        _print_column_indexes(columns, width, row_index_width, negative=neg_index)
    top = _horizontal_border(
        left=border["top_left"],
        middle=border["horizontal_top"],
        right=border["top_right"],
        horizontal=border["horizontal"],
        columns=columns,
        width=width,
    )
    if show_index:
        top = " " * (row_index_width + 1) + top
    print(top)
    for row_number, row in enumerate(matrix):
        if show_index:
            current_index = -row_number - 1 if neg_index else row_number
            prefix = f"{current_index:>{row_index_width}} {border['vertical']}"
        else:
            prefix = border["vertical"]
        values = "".join(f"{value:^{width}}{border['vertical']}" for value in row)
        print(prefix + values)
        if row_number < len(matrix) - 1:
            middle = _horizontal_border(
                left=border["vertical_left"],
                middle=border["intersection"],
                right=border["vertical_right"],
                horizontal=border["horizontal"],
                columns=columns,
                width=width,
            )
            if show_index:
                middle = " " * (row_index_width + 1) + middle
            print(middle)
    bottom = _horizontal_border(
        left=border["bottom_left"],
        middle=border["horizontal_bottom"],
        right=border["bottom_right"],
        horizontal=border["horizontal"],
        columns=columns,
        width=width,
    )
    if show_index:
        bottom = " " * (row_index_width + 1) + bottom
    print(bottom)


def show_matrix(
    m: Sequence[Sequence[Any]],
    width: int = 4,
    style: str = "light",
    borderless: bool = False,
    index: bool = False,
    neg_index: bool = False,
    sep: int = 1,
    color: Callable[[str], str] | None = None,
) -> None:
    """Print a multi-dimensional matrix to standard output with custom
    styles and borders.

    Supports custom frame styles, borderless grid views, optional index
    mapping, and ANSI color integration.

    Args:
        m (Sequence[Sequence[Any]]): Two-dimensional collection or matrix
            to display.
        width (int, optional): Minimum cell display width. Defaults to ``4``.
        style (str, optional): Visual theme name defined in :data:`BORDER`.
            Defaults to ``"light"``.
        borderless (bool, optional): If ``True``, omits grid framing lines.
            Defaults to ``False``.
        index (bool, optional): If ``True``, displays standard positive
            zero-based indexes. Defaults to ``False``.
        neg_index (bool, optional): If ``True``, displays negative positional
            indexes. Defaults to ``False``.
        sep (int, optional): Horizontal character separation gap used in
            borderless mode. Defaults to ``1``.
        color (Callable[[str], str] | None, optional): Callable filter
            applied to style borders. Defaults to ``None``.

    Raises:
        ValueError: If ``width`` or ``sep`` is negative, or if internal
            rows have mismatched lengths.
        KeyError: If the specified border style does not exist.

    Examples:

        >>> show_matrix([[1, 2, 3], [4, 5, 6]])
        ┌────┬────┬────┐
        │ 1  │ 2  │ 3  │
        ├────┼────┼────┤
        │ 4  │ 5  │ 6  │
        └────┴────┴────┘

        >>> show_matrix(
        ...     [[1, 2, 3], [4, 5, 6]],
        ...     borderless=True,
        ...     width=1,
        ... )
        1 2 3
        4 5 6
    """
    if width < 0:
        raise ValueError("Width must be non-negative.")
    if sep < 0:
        raise ValueError("Separator must be non-negative.")
    _validate_matrix(m)
    if not m or not m[0]:
        return
    display_width = _matrix_width(m, width)
    if borderless:
        _print_borderless(m, width=display_width, sep=sep)
        return
    _print_bordered(
        m,
        width=display_width,
        border=_get_border(style),
        color=color,
        index=index,
        neg_index=neg_index,
    )
