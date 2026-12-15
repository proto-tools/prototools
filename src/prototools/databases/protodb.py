from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Generator, Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Literal, overload

type JSON = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None
type RootType = dict[str, JSON] | list[JSON]
type DatabaseMode = Literal["dict", "list"]


class ProtoDB:
    """Simple JSON-based file database.

    Each database is stored in a ``.pdb`` file.
    The database root can be either a JSON object or a JSON array.

    ``ProtoDB`` supports two JSON root types:

    - ``dict``: key/value database.
    - ``list``: sequence database.

    When an existing file is opened, its JSON root type determines the
    active database mode.

    Object databases provide key/value operations:

        >>> db = ProtoDB("users")
        >>> db.set("1", {"name": "Alice"})
        >>> db.get("1")
        {'name': 'Alice'}

    List databases provide sequence operations:

        >>> db = ProtoDB("songs", mode="list")
        >>> db.append({"title": "The Extremist"})
        >>> db[0]
        {'title': 'The Extremist'}

    Args:
        filename(str | Path): Database filename. The ``.pdb`` suffix is
            added automatically when necessary.
        mode (DatabaseMode): Initial root database type. ``"dict"``
            creates an object database and ``"list"`` creates an array
            database. Defaults to ``"dict"``.

    Raises:
        ValueError: If an invalid mode is provided.
        TypeError: If an operation is incompatible with the current
            database root type.
    """

    __slots__ = ("_batch_depth", "_data", "_dirty", "filename", "mode")

    def __init__(self, filename: str | Path, *, mode: DatabaseMode = "dict") -> None:
        if mode not in ("dict", "list"):
            raise ValueError(
                f"Invalid database mode: {mode!r}. Expected 'dict' or 'list'."
            )
        self.filename = self._database_path(filename)
        self.mode = mode
        self._data: RootType = self._empty_data()
        self._batch_depth = 0
        self._dirty = False
        self._load()

    @staticmethod
    def _database_path(filename: str | Path) -> Path:
        """Build and return the database path.

        The supplied directory is preserved. Only the ``.pdb`` suffix
        is added when it is missing.

        Args:
            filename (str | Path): Database filename.

        Returns:
            Path: Path ending in ``.pdb``.

        Examples:
            ``"songs"`` -> ``Path("songs.pdb")``

            ``"data/songs"`` -> ``Path("data/songs.pdb")``

            ``"data/songs.pdb"`` -> ``Path("data/songs.pdb")``
        """
        path = Path(filename)
        return path if path.suffix == ".pdb" else path.with_suffix(".pdb")

    @property
    def path(self) -> Path:
        """Return the database path."""
        return self.filename

    @property
    def absolute_path(self) -> Path:
        """Return the absolute database path."""
        return self.filename.absolute()

    def _empty_data(self) -> RootType:
        """Return an empty root matching the configured mode.

        Returns:
            RootType: An empty dictionary or list based on ``self.mode``.
        """
        return [] if self.mode == "list" else {}

    @property
    def is_list(self) -> bool:
        """Whether the database root is a list."""
        return isinstance(self._data, list)

    @property
    def is_dict(self) -> bool:
        """Whether the database root is a dictionary."""
        return isinstance(self._data, dict)

    def _load(self) -> None:
        """Load database data from disk.

        If the file exists, its JSON root determines the database mode.

        Missing files remain empty and use the configured ``mode``.

        Invalid JSON is ignored and the database remains empty.
        """
        if not self.filename.exists():
            return
        try:
            with self.filename.open("r", encoding="utf-8") as file:
                data: Any = json.load(file)
        except (OSError, json.JSONDecodeError):
            return
        if isinstance(data, dict):
            self._data = data
            self.mode = "dict"
        elif isinstance(data, list):
            self._data = data
            self.mode = "list"

    def _save(self) -> None:
        """Persist the current database to disk atomically."""
        if self._batch_depth > 0:
            self._dirty = True
            return
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            dir=self.filename.parent,
            prefix=f".{self.filename.name}.",
            suffix=".tmp",
        )
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(self._data, file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            tmp_path.replace(self.filename)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise
        finally:
            self._dirty = False

    @contextmanager
    def batch(self) -> Generator[None, None, None]:
        """Group multiple mutations into a single disk write."""
        self._batch_depth += 1
        try:
            yield
        finally:
            self._batch_depth -= 1
            if self._batch_depth == 0 and self._dirty:
                self._save()

    def reload(self) -> None:
        """Reload the database from disk.

        Unsaved in-memory changes are discarded.

        If the file does not exist, the database becomes empty using
        the current mode.
        """
        self._dirty = False
        self._data = self._empty_data()
        self._load()

    def clear(self) -> None:
        """Remove all entries while preserving the current mode."""
        self._data = self._empty_data()
        self._save()

    def _require_dict(self) -> dict[str, JSON]:
        """Return the root as a dictionary.

        Returns:
            dict[str, JSON]: The inner dictionary reference.

        Raises:
            TypeError: If this database uses list mode.
        """
        if not isinstance(self._data, dict):
            raise TypeError(
                "This database uses list mode; key/value operations are not available."
            )
        return self._data

    def set(self, key: str, value: JSON) -> None:
        """Set a value in an object database.

        Existing values associated with ``key`` are replaced.

        Args:
            key (str): Entry key.
            value (JSON): Value to store.
        """
        data = self._require_dict()
        data[key] = value
        self._save()

    def update(self, values: dict[str, JSON]) -> None:
        """Update multiple entries in an object database.

        Args:
            values (dict[str, JSON]): Entries to add or replace.
        """
        data = self._require_dict()
        data.update(values)
        self._save()

    def delete(self, key: str) -> None:
        """Delete an entry from an object database.

        Args:
            key (str): Entry key.

        Note:
            Missing keys are ignored.
        """
        data = self._require_dict()
        if key not in data:
            return
        del data[key]
        self._save()

    @overload
    def get(self, key: str) -> JSON: ...

    @overload
    def get(self, key: str, default: JSON) -> JSON: ...

    def get(self, key: str, default: JSON = None) -> JSON:
        """Get a value from an object database.

        Args:
            key (str): Entry key.
            default (JSON): Value returned when the key is missing.
                Defaults to ``None``.

        Returns:
            JSON: Stored value or ``default``.
        """
        return self._require_dict().get(key, default)

    def get_all(self) -> dict[str, JSON]:
        """Return all entries from an object database.

        Returns:
            dict[str, JSON]: A copy of the database contents.
        """
        return self._require_dict().copy()

    def keys(self) -> list[str]:
        """Return all keys from an object database.

        Returns:
            list[str]: Stored keys.
        """
        return list(self._require_dict())

    def values(self) -> list[JSON]:
        """Return all values from an object database.

        Returns:
            list[JSON]: Stored values.
        """
        return list(self._require_dict().values())

    def search(self, query: str) -> Generator[JSON, None, None]:
        """Search object database entries by key.

        Args:
            query (str): Text to search for in the keys.

        Yields:
            JSON: Values whose keys contain ``query``.
        """
        for key, value in self._require_dict().items():
            if query in key:
                yield value

    def _require_list(self) -> list[JSON]:
        """Return the root as a list.

        Returns:
            list[JSON]: The inner list reference.

        Raises:
            TypeError: If this database uses dictionary mode.
        """
        if not isinstance(self._data, list):
            raise TypeError(
                "This database uses dict mode; list operations are not available."
            )
        return self._data

    def append(self, value: JSON) -> None:
        """Append a value to a list database.

        Args:
            value (JSON): Value to append.
        """
        self._require_list().append(value)
        self._save()

    def extend(self, values: Sequence[JSON]) -> None:
        """Append multiple values to a list database.

        Args:
            values (list[JSON]): Values to extend.
        """
        self._require_list().extend(values)
        self._save()

    def insert(self, index: int, value: JSON) -> None:
        """Insert a value at ``index`` in a list database.

        Args:
            index (int): Insertion index position.
            value (JSON): Value to insert.
        """
        self._require_list().insert(index, value)
        self._save()

    def pop(self, index: int = -1) -> JSON:
        """Remove and return a value from a list database.

        Args:
            index (int): Index of the element to pop. Defaults to ``-1``.

        Returns:
            JSON: The popped value.
        """
        data = self._require_list()
        value = data.pop(index)
        self._save()
        return value

    def remove(self, value: JSON) -> None:
        """Remove the first matching value from a list database.

        Args:
            value (JSON): Value to remove.
        """
        self._require_list().remove(value)
        self._save()

    def get_list(self) -> list[JSON]:
        """Return all values from a list database.

        Returns:
            list[JSON]: A copy of the database list contents.
        """
        return self._require_list().copy()

    def __len__(self) -> int:
        """int: Return the number of root entries."""
        return len(self._data)

    def __iter__(self) -> Iterator[JSON]:
        """Iterator[JSON]: Iterate over root values or list entries."""
        return iter(self._data)

    def __contains__(self, value: JSON) -> bool:
        """Return whether a value exists in the database.

        Args:
            value (Any): Key (for dict) or item (for list) to check.

        Returns:
            bool: ``True`` if present, ``False`` otherwise.
        """
        return value in self._data

    def __getitem__(self, key: int | str) -> JSON:
        """Return an item by dictionary key or list index.

        Args:
            key (int | str): String key for dict databases or integer
                index for list databases.

        Returns:
            JSON: Retrieved value.
        """
        if isinstance(self._data, dict):
            if not isinstance(key, str):
                raise TypeError("Dictionary databases require string keys.")
            return self._data[key]
        if not isinstance(key, int):
            raise TypeError("List databases require integer indexes.")
        return self._data[key]

    def __setitem__(self, key: int | str, value: JSON) -> None:
        """Set an item by dictionary key or list index.

        Args:
            key (int | str): String key or integer index.
            value (JSON): Value to assign.
        """
        if isinstance(self._data, dict):
            if not isinstance(key, str):
                raise TypeError("Dictionary databases require string keys.")
            self.set(key, value)
            return
        if not isinstance(key, int):
            raise TypeError("List databases require integer indexes.")
        self._data[key] = value
        self._save()

    def __delitem__(self, key: int | str) -> None:
        """Delete an item by dictionary key or list index.

        Args:
            key (int | str): String key or integer index.
        """
        if isinstance(self._data, dict):
            if not isinstance(key, str):
                raise TypeError("Dictionary databases require string keys.")
            self.delete(key)
            return
        if not isinstance(key, int):
            raise TypeError("List databases require integer indexes.")
        del self._data[key]
        self._save()
