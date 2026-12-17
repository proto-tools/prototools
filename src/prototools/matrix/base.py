from random import randint, random

type Matrix[T] = list[list[T]]


def arange(rows: int, cols: int, start: int = 1, step: int = 1) -> Matrix:
    """Build a ``rows x cols`` matrix filled with sequential integer values.

    Args:
        rows (int): Number of rows. Must be non-negative.
        cols (int): Number of columns. Must be non-negative.
        start (int, optional): Starting integer value for the first element.
            Defaults to 1.
        step (int, optional): Increment between consecutive elements. Must be
            non-zero. Defaults to 1.

    Returns:
        Matrix[int]: A 2D list of shape ``rows x cols`` populated in row-major order.

    Raises:
        ValueError: If ``rows`` or ``cols`` is negative, or if ``step`` is zero.

    Examples:
        >>> arange_matrix(2, 3)
        [[1, 2, 3], [4, 5, 6]]
        >>> arange_matrix(2, 2, start=0, step=5)
        [[0, 5], [10, 15]]
    """
    if rows < 0 or cols < 0:
        raise ValueError("Matrix dimensions must be non-negative")
    if step == 0:
        raise ValueError("Step must not be zero")
    if rows == 0:
        return []
    row_stride = cols * step
    return [
        list(range(start + r * row_stride, start + (r + 1) * row_stride, step))
        for r in range(rows)
    ]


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
