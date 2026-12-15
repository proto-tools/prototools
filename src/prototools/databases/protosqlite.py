from __future__ import annotations

import csv
import json
import re
import sqlite3
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from types import TracebackType
from typing import Any, Self

type SQLiteValue = None | int | float | str | bytes
type Row = dict[str, Any]

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class SQLiteDB:
    """Small, typed SQLite database wrapper.

    The class provides a compact API around ``sqlite3`` while keeping
    query values parameterized. Pass untrusted user input only via
    ``parameters``, never inside ``where`` or ``order_by``.

    Args:
        filename: SQLite database path.
        timeout: Number of seconds to wait for a locked database.
        check_same_thread: Whether SQLite enforces same-thread access.

    Example:
        >>> with SQLiteDB("users.db") as db:
        ...     db.create_table(
        ...         "users",
        ...         {
        ...             "id": "INTEGER PRIMARY KEY",
        ...             "name": "TEXT NOT NULL",
        ...         },
        ...     )
        ...     db.insert("users", {"name": "Alice"})
        ...     db.select_one("users")
        {'id': 1, 'name': 'Alice'}
    """

    def __init__(
        self,
        filename: str | Path,
        *,
        timeout: float = 5.0,
        check_same_thread: bool = True,
    ) -> None:
        self.filename = Path(filename)
        self.timeout = timeout
        self.check_same_thread = check_same_thread
        self._connection: sqlite3.Connection | None = None

    @property
    def connection(self) -> sqlite3.Connection:
        """Return the active SQLite connection.

        Raises:
            RuntimeError: If the database is not open.
        """
        if self._connection is None:
            raise RuntimeError("Database is not open")
        return self._connection

    def open(self) -> Self:
        """Open the database connection.

        Calling ``open`` on an already-open database has no effect.
        """
        if self._connection is not None:
            return self
        self._connection = sqlite3.connect(
            self.filename,
            timeout=self.timeout,
            check_same_thread=self.check_same_thread,
        )
        self._connection.row_factory = sqlite3.Row
        return self

    def _close_connection(self, *, commit: bool) -> None:
        """Close the active connection, optionally committing first."""
        if self._connection is None:
            return
        try:
            if commit:
                self._connection.commit()
        finally:
            self._connection.close()
            self._connection = None

    def close(self) -> None:
        """Commit pending changes and close the connection."""
        self._close_connection(commit=True)

    def commit(self) -> None:
        """Commit the current transaction."""
        self.connection.commit()

    def rollback(self) -> None:
        """Rollback the current transaction."""
        self.connection.rollback()

    def execute(
        self, sql: str, parameters: Sequence[SQLiteValue] = ()
    ) -> sqlite3.Cursor:
        """Execute a parameterized SQL statement."""
        return self.connection.execute(sql, parameters)

    def executemany(
        self, sql: str, parameters: Iterable[Sequence[SQLiteValue]]
    ) -> sqlite3.Cursor:
        """Execute a SQL statement against multiple parameter sets."""
        return self.connection.executemany(sql, parameters)

    def create_table(
        self, table: str, columns: Mapping[str, str], *, if_not_exists: bool = True
    ) -> None:
        """Create a table from a mapping of column names to SQL types.

        Example:
            >>> db.create_table(
            ...     "users",
            ...     {
            ...         "id": "INTEGER PRIMARY KEY",
            ...         "name": "TEXT NOT NULL",
            ...         "age": "INTEGER",
            ...     },
            ... )
        """
        self._validate_identifier(table)
        if not columns:
            raise ValueError("At least one column is required")
        definitions = []
        for name, definition in columns.items():
            self._validate_identifier(name)
            if not definition.strip():
                raise ValueError(f"Invalid SQL definition for column: {name}")
            definitions.append(f"{name} {definition}")
        exists = "IF NOT EXISTS " if if_not_exists else ""
        sql = f"CREATE TABLE {exists}{table} ({', '.join(definitions)})"
        self.execute(sql)
        self.commit()

    def insert(self, table: str, data: Mapping[str, SQLiteValue]) -> int | None:
        """Insert one row and return its row ID."""
        self._validate_identifier(table)
        if not data:
            raise ValueError("Insert data cannot be empty")
        cols = list(data)
        self._validate_identifiers(cols)
        placeholders = ", ".join("?" for _ in cols)
        column_sql = ", ".join(cols)
        sql = f"INSERT INTO {table} ({column_sql}) VALUES ({placeholders})"
        cursor = self.execute(sql, tuple(data[col] for col in cols))
        self.commit()
        return cursor.lastrowid

    def insert_many(
        self, table: str, rows: Sequence[Mapping[str, SQLiteValue]]
    ) -> None:
        """Insert multiple rows in a single operation."""
        self._validate_identifier(table)
        if not rows:
            return
        columns = list(rows[0])
        if not columns:
            raise ValueError("Insert data cannot be empty")
        self._validate_identifiers(columns)
        column_sql = ", ".join(columns)
        placeholders = ", ".join("?" for _ in columns)
        sql = f"INSERT INTO {table} ({column_sql}) VALUES ({placeholders})"
        parameters = [tuple(row[column] for column in columns) for row in rows]
        self.executemany(sql, parameters)
        self.commit()

    def select(
        self,
        table: str,
        *,
        columns: Sequence[str] = ("*",),
        where: str | None = None,
        parameters: Sequence[SQLiteValue] = (),
        order_by: str | None = None,
        limit: int | None = None,
    ) -> list[Row]:
        """Return rows matching the given query conditions."""
        self._validate_identifier(table)
        if tuple(columns) != ("*",):
            self._validate_identifiers(columns)
        column_sql = ", ".join(columns)
        sql = f"SELECT {column_sql} FROM {table}"
        if where and where.strip():
            sql += f" WHERE {where}"
        if order_by and order_by.strip():
            sql += f" ORDER BY {order_by}"
        query_params: list[SQLiteValue] = list(parameters)
        if limit is not None:
            if isinstance(limit, bool) or limit < 0:
                raise ValueError("limit must be non-negative integer")
            sql += " LIMIT ?"
            query_params.append(limit)
        cursor = self.execute(sql, query_params)
        return [dict(row) for row in cursor.fetchall()]

    def select_one(
        self,
        table: str,
        *,
        columns: Sequence[str] = ("*",),
        where: str | None = None,
        parameters: Sequence[SQLiteValue] = (),
        order_by: str | None = None,
    ) -> Row | None:
        """Return the first matching row or ``None``."""
        rows = self.select(
            table,
            columns=columns,
            where=where,
            parameters=parameters,
            order_by=order_by,
            limit=1,
        )
        return rows[0] if rows else None

    def update(
        self,
        table: str,
        values: Mapping[str, SQLiteValue],
        *,
        where: str,
        parameters: Sequence[SQLiteValue] = (),
    ) -> int:
        """Update rows and return the number of affected rows."""
        self._validate_identifier(table)
        if not values:
            raise ValueError("Update values cannot be empty")
        if not where or not where.strip():
            raise ValueError("WHERE clause cannot be empty")
        columns = list(values)
        self._validate_identifiers(columns)
        assignments = ", ".join(f"{column} = ?" for column in columns)
        sql = f"UPDATE {table} SET {assignments} WHERE {where}"
        query_parameters = tuple(values[column] for column in columns)
        query_parameters += tuple(parameters)
        cursor = self.execute(sql, query_parameters)
        self.commit()
        return cursor.rowcount

    def delete(
        self, table: str, *, where: str, parameters: Sequence[SQLiteValue] = ()
    ) -> int:
        """Delete rows and return the number of affected rows."""
        self._validate_identifier(table)
        if not where or not where.strip():
            raise ValueError("WHERE clause cannot be empty")
        sql = f"DELETE FROM {table} WHERE {where}"
        cursor = self.execute(sql, parameters)
        self.commit()
        return cursor.rowcount

    def count(
        self,
        table: str,
        *,
        where: str | None = None,
        parameters: Sequence[SQLiteValue] = (),
    ) -> int:
        """Return the number of rows matching the conditions."""
        self._validate_identifier(table)
        sql = f"SELECT COUNT(*) FROM {table}"
        if where and where.strip():
            sql += f" WHERE {where}"
        cursor = self.execute(sql, parameters)
        return int(cursor.fetchone()[0])

    def table_exists(self, table: str) -> bool:
        """Return whether a table exists."""
        self._validate_identifier(table)
        row = self.select_one(
            "sqlite_master",
            columns=("name",),
            where="type = ? AND name = ?",
            parameters=("table", table),
        )
        return row is not None

    def transaction(self) -> sqlite3.Connection:
        """Return the connection for explicit transaction handling."""
        return self.connection

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self._connection is None:
            return
        if exc_type is not None:
            self.rollback()
            self._close_connection(commit=False)
            return
        self.close()

    @staticmethod
    def _validate_identifier(identifier: str) -> None:
        if not _IDENTIFIER.fullmatch(identifier):
            raise ValueError(f"Invalid SQL identifier: {identifier!r}")

    @classmethod
    def _validate_identifiers(cls, identifiers: Iterable[str]) -> None:
        for identifier in identifiers:
            cls._validate_identifier(identifier)


def to_csv(rows: Iterable[Mapping[str, Any]], filename: str | Path) -> None:
    """Write database rows to a CSV file."""
    rows = list(rows)
    if not rows:
        Path(filename).write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0])
    with Path(filename).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def to_json(data: Any, filename: str | Path) -> None:
    """Write data to a JSON file."""
    with Path(filename).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def to_txt(rows: Iterable[Iterable[Any]], filename: str | Path) -> None:
    """Write rows to a plain text file."""
    with Path(filename).open("w", encoding="utf-8") as file:
        for row in rows:
            file.write(", ".join(map(str, row)))
            file.write("\n")
