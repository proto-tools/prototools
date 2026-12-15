from collections.abc import Callable, Sequence
from typing import Any

from .format import text_width


def normalize_table_data(
    data: dict[Any, Any] | Sequence[Any],
) -> tuple[list[Any] | None, list[list[Any]]]:
    """Normalize table data into headers and rows.

    Dictionaries are converted into two-column rows. A sequence of
    dictionaries uses the keys from the first dictionary as headers.
    Other sequences are treated as rows without headers.

    Args:
        data (dict[Any, Any] | Sequence[Any]): Source data to normalize.

    Returns:
        tuple[list[Any] | None, list[list[Any]]]: A tuple containing
            optional headers and normalized rows.

    Raises:
        TypeError: If a sequence contains mixed dictionary and
            non-dictionary rows.
        ValueError: If dictionaries have different keys.
    """
    if isinstance(data, dict):
        return None, [[key, value] for key, value in data.items()]
    if not data:
        return None, []
    first = data[0]
    if isinstance(first, dict):
        headers = list(first.keys())
        rows = []
        for item in data:
            if not isinstance(item, dict):
                raise TypeError(
                    "All table rows must be dictionaries when the first "
                    "row is a dictionary."
                )
            if list(item.keys()) != headers:
                raise ValueError("All table dictionaries must have the same keys.")
            rows.append([item[key] for key in headers])
        return headers, rows
    return None, [list(row) for row in data]


def calculate_column_widths(
    rows: Sequence[Sequence[Any]], headers: Sequence[Any] | None = None
) -> list[int]:
    """Calculate the visual width required by each table column.

    ANSI escape sequences are excluded from the calculated width.
    All rows must contain the same number of columns.

    Args:
        rows (Sequence[Sequence[Any]]): Table rows.
        headers (Sequence[Any] | None): Optional table headers.

    Returns:
        list[int]: Maximum visual width required by each column.

    Raises:
        ValueError: If rows have different numbers of columns or the
            number of headers does not match the number of columns.
    """
    if not rows:
        if headers is None:
            return []
        return [text_width(str(header)) for header in headers]
    column_count = len(rows[0])
    for row in rows:
        if len(row) != column_count:
            raise ValueError("All table rows must have the same number of columns.")
    if headers is not None and len(headers) != column_count:
        raise ValueError("Headers must have the same number of columns as table rows.")
    widths = [0] * column_count
    for row in rows:
        for index, value in enumerate(row):
            widths[index] = max(widths[index], text_width(str(value)))
    if headers is not None:
        for index, header in enumerate(headers):
            widths[index] = max(widths[index], text_width(str(header)))
    return widths


def show_cols(
    data: Sequence[int],
    chars: str | None = None,
    fg: Callable[[str], str] | None = None,
    bg: Callable[[str], str] | None = None,
) -> str:
    """Render numeric values as vertical columns.

    Args:
        data (Sequence[int]): Data to be shown.
        chars (str | None): Character to be used.
            Defaults to ``None``.
        fg (Callable, optional): Foreground color.
            Defaults to ``None``.
        bg (Callable, optional): Background color.
            Defaults to ``None``.

    Example:

        >>> data = [4, 3, 0, 2, 1]
        >>> print(show_cols(data))
        █ ░ ░ ░ ░
        █ █ ░ ░ ░
        █ █ ░ █ ░
        █ █ ░ █ █
    """
    if not data:
        return ""
    if chars is None:
        chars = "\u2588"
    maximum = max(data)

    def foreground(value: str) -> str:
        return fg(value) if fg is not None else value

    def background(value: str) -> str:
        return bg(value) if bg is not None else value

    lines = []
    for level in range(maximum, 0, -1):
        cells = [
            foreground(chars) if value >= level else background("\u2591")
            for value in data
        ]
        lines.append(" ".join(cells))
    return "\n".join(lines)
