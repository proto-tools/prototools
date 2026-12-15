from __future__ import annotations

import json
from pathlib import Path
from typing import Literal, overload

ReadMode = Literal["lines", "text", "json"]
type JSON = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None


@overload
def get_data(
    filename: str | Path, mode: Literal["lines"] = "lines", encoding: str = "utf-8"
) -> list[str]: ...


@overload
def get_data(
    filename: str | Path, mode: Literal["text"], encoding: str = "utf-8"
) -> str: ...


@overload
def get_data(
    filename: str | Path, mode: Literal["json"], encoding: str = "utf-8"
) -> JSON: ...


def get_data(
    filename: str | Path, mode: ReadMode = "lines", encoding: str = "utf-8"
) -> list[str] | str | JSON:
    """Read data from a text or JSON file.

    The function provides a small convenience API for the most common
    file-reading operations. The requested ``mode`` determines how the
    file contents are returned.

    Args:
        filename (str | Path): Path to the file to read. Both strings and
            :class:`pathlib.Path` objects are supported.
        mode (Literal["lines", "text", "json"]): Reading mode.

            - ``"lines"``: Read the file and return its contents as a
              list of lines without trailing newline characters.
            - ``"text"``: Read and return the complete file contents as
              a single string.
            - ``"json"``: Parse the file as JSON and return the decoded
              Python object.

            Defaults to ``"lines"``.
        encoding (str): Text encoding used when opening the file.
            Defaults to ``"utf-8"``.

    Returns:
        list[str]: The file contents as individual lines when ``mode="lines"``.
        str: The complete file contents when ``mode="text"``.
        JSON: The Python object decoded from the JSON document when ``mode="json"``.

    Raises:
        ValueError: If ``mode`` is not one of ``"lines"``, ``"text"``,
            or ``"json"``.
        FileNotFoundError: If ``filename`` does not exist.
        IsADirectoryError: If ``filename`` refers to a directory.
        PermissionError: If the file cannot be opened due to insufficient
            permissions.
        UnicodeDecodeError: If the file cannot be decoded using the
            specified ``encoding``.
        json.JSONDecodeError: If ``mode="json"`` and the file does not
            contain valid JSON.

    Examples:
        >>> lines = get_data("data.txt")
        >>> lines
        ['line 1', 'line 2', 'line 3']

        >>> text = get_data("data.txt", mode="text")
        >>> print(text)
        line 1
        line 2
        line 3

        >>> data = get_data("data.json", mode="json")
        >>> data
        {'key1': 'value1', 'key2': 'value2'}

        >>> data = get_data(Path("config.json"), mode="json")
        >>> data["key1"]
        'value1'
    """
    path = Path(filename)
    if mode == "lines":
        return path.read_text(encoding=encoding).splitlines()
    if mode == "text":
        return path.read_text(encoding=encoding)
    if mode == "json":
        with path.open("r", encoding=encoding) as file:
            return json.load(file)
    raise ValueError(
        f"Unsupported mode: {mode!r}. Expected one of: 'lines', 'text', or 'json'."
    )
