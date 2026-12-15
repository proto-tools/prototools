from pathlib import Path

import pytest

from prototools.databases.protosqlite import SQLiteDB, to_csv, to_json, to_txt


def create_users_table(db: SQLiteDB) -> None:
    db.create_table(
        "users",
        {"id": "INTEGER PRIMARY KEY", "name": "TEXT NOT NULL", "age": "INTEGER"},
    )


def test_database_is_closed_by_default(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db")
    with pytest.raises(RuntimeError, match="Database is not open"):
        db.commit()


def test_open_returns_database(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db")
    assert db.open() is db


def test_open_is_idempotent(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db")
    db.open()
    connection = db.connection
    db.open()
    assert db.connection is connection


def test_close_is_idempotent(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db")
    db.open()
    db.close()
    db.close()
    with pytest.raises(RuntimeError, match="Database is not open"):
        db.commit()


def test_create_table(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    db.create_table("users", {"id": "INTEGER PRIMARY KEY", "name": "TEXT NOT NULL"})
    assert db.table_exists("users")


def test_create_table_if_not_exists(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    db.create_table("users", {"id": "INTEGER PRIMARY KEY", "name": "TEXT"})
    db.create_table("users", {"id": "INTEGER PRIMARY KEY", "name": "TEXT"})


def test_create_table_requires_columns(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    with pytest.raises(ValueError, match="At least one column is required"):
        db.create_table("users", {})


def test_create_table_rejects_invalid_table_name(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    with pytest.raises(ValueError, match="Invalid SQL identifier"):
        db.create_table("users; DROP TABLE users", {"id": "INTEGER"})


def test_create_table_rejects_invalid_column_name(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    with pytest.raises(ValueError, match="Invalid SQL identifier"):
        db.create_table("users", {"name; DROP TABLE users": "TEXT"})


def test_insert_returns_row_id(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    row_id = db.insert("users", {"name": "Alice", "age": 30})
    assert row_id == 1


def test_insert_and_select_one(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert("users", {"name": "Alice", "age": 30})
    row = db.select_one("users", where="name = ?", parameters=("Alice",))
    assert row == {"id": 1, "name": "Alice", "age": 30}


def test_insert_requires_data(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    with pytest.raises(ValueError, match="Insert data cannot be empty"):
        db.insert("users", {})


def test_insert_uses_parameters(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    name = "Robert'); DROP TABLE users; --"
    db.insert("users", {"name": name, "age": 30})
    row = db.select_one("users", where="name = ?", parameters=(name,))
    assert row is not None
    assert row["name"] == name
    assert db.table_exists("users")


def test_insert_many(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert_many(
        "users",
        [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 25},
            {"name": "Charlie", "age": 40},
        ],
    )
    assert db.count("users") == 3


def test_insert_many_with_empty_rows_does_nothing(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert_many("users", [])
    assert db.count("users") == 0


def test_select_returns_all_rows(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert_many("users", [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}])
    rows = db.select("users")
    assert rows == [
        {"id": 1, "name": "Alice", "age": 30},
        {"id": 2, "name": "Bob", "age": 25},
    ]


def test_select_specific_columns(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert("users", {"name": "Alice", "age": 30})
    rows = db.select("users", columns=("name", "age"))
    assert rows == [{"name": "Alice", "age": 30}]


def test_select_with_where(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert_many("users", [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 17}])
    rows = db.select("users", where="age >= ?", parameters=(18,))
    assert rows == [{"id": 1, "name": "Alice", "age": 30}]


def test_select_with_order_by(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert_many(
        "users",
        [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 20},
            {"name": "Charlie", "age": 40},
        ],
    )
    rows = db.select("users", order_by="age DESC")
    assert [row["name"] for row in rows] == ["Charlie", "Alice", "Bob"]


def test_select_with_limit(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert_many(
        "users",
        [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 20},
            {"name": "Charlie", "age": 40},
        ],
    )
    rows = db.select("users", order_by="id", limit=2)
    assert len(rows) == 2
    assert [row["name"] for row in rows] == ["Alice", "Bob"]


def test_select_rejects_negative_limit(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    with pytest.raises(ValueError, match="limit must be non-negative"):
        db.select("users", limit=-1)


def test_select_one_returns_none_when_not_found(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    assert db.select_one("users", where="id = ?", parameters=(999,)) is None


def test_update_returns_affected_rows(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert("users", {"name": "Alice", "age": 30})
    affected = db.update("users", {"age": 31}, where="name = ?", parameters=("Alice",))
    assert affected == 1
    row = db.select_one("users", where="name = ?", parameters=("Alice",))
    assert row is not None
    assert row["age"] == 31


def test_update_requires_values(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    with pytest.raises(ValueError, match="Update values cannot be empty"):
        db.update("users", {}, where="id = ?", parameters=(1,))


def test_update_uses_parameters(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert("users", {"name": "Alice", "age": 30})
    malicious_value = "Bob'; DROP TABLE users; --"
    db.update("users", {"name": malicious_value}, where="id = ?", parameters=(1,))
    row = db.select_one("users", where="id = ?", parameters=(1,))
    assert row is not None
    assert row["name"] == malicious_value
    assert db.table_exists("users")


def test_delete_returns_affected_rows(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert("users", {"name": "Alice", "age": 30})
    affected = db.delete("users", where="name = ?", parameters=("Alice",))
    assert affected == 1
    assert db.count("users") == 0


def test_delete_missing_row_returns_zero(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    affected = db.delete("users", where="id = ?", parameters=(999,))
    assert affected == 0


def test_count(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.insert_many(
        "users",
        [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 17},
            {"name": "Charlie", "age": 40},
        ],
    )
    assert db.count("users") == 3
    assert db.count("users", where="age >= ?", parameters=(18,)) == 2


def test_table_exists(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    assert not db.table_exists("users")
    create_users_table(db)
    assert db.table_exists("users")


def test_table_exists_rejects_invalid_identifier(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    with pytest.raises(ValueError, match="Invalid SQL identifier"):
        db.table_exists("users; DROP TABLE users")


def test_execute_returns_cursor(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    cursor = db.execute("SELECT 1 AS value")
    assert cursor.fetchone()["value"] == 1


def test_executemany(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.executemany(
        "INSERT INTO users (name, age) VALUES (?, ?)", [("Alice", 30), ("Bob", 20)]
    )
    db.commit()
    assert db.count("users") == 2


def test_rollback(tmp_path: Path) -> None:
    db = SQLiteDB(tmp_path / "test.db").open()
    create_users_table(db)
    db.execute("INSERT INTO users (name, age) VALUES (?, ?)", ("Alice", 30))
    db.rollback()
    assert db.count("users") == 0


def test_context_manager_opens_and_closes_database(tmp_path: Path) -> None:
    path = tmp_path / "test.db"
    with SQLiteDB(path) as db:
        create_users_table(db)
        db.insert("users", {"name": "Alice", "age": 30})
    with pytest.raises(RuntimeError, match="Database is not open"):
        db.commit()
    assert path.exists()


def test_context_manager_rolls_back_on_exception(tmp_path: Path) -> None:
    path = tmp_path / "test.db"
    with pytest.raises(RuntimeError), SQLiteDB(path) as db:
        create_users_table(db)
        db.execute("INSERT INTO users (name, age) VALUES (?, ?)", ("Alice", 30))
        raise RuntimeError("failure")
    with SQLiteDB(path) as db:
        assert db.count("users") == 0


def test_database_persists_between_instances(tmp_path: Path) -> None:
    path = tmp_path / "test.db"
    with SQLiteDB(path) as db:
        create_users_table(db)
        db.insert("users", {"name": "Alice", "age": 30})
    with SQLiteDB(path) as db:
        assert db.select_one("users") == {"id": 1, "name": "Alice", "age": 30}


def test_to_csv(tmp_path: Path) -> None:
    path = tmp_path / "users.csv"
    rows = [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]
    to_csv(rows, path)
    assert path.read_text(encoding="utf-8") == ("id,name\r\n1,Alice\r\n2,Bob\r\n")


def test_to_csv_empty_data(tmp_path: Path) -> None:
    path = tmp_path / "users.csv"
    to_csv([], path)
    assert path.read_text(encoding="utf-8") == ""


def test_to_json(tmp_path: Path) -> None:
    path = tmp_path / "users.json"
    data = {"users": [{"name": "Alice"}, {"name": "Bob"}]}
    to_json(data, path)
    assert path.read_text(encoding="utf-8") == (
        "{\n"
        '  "users": [\n'
        "    {\n"
        '      "name": "Alice"\n'
        "    },\n"
        "    {\n"
        '      "name": "Bob"\n'
        "    }\n"
        "  ]\n"
        "}"
    )


def test_to_txt(tmp_path: Path) -> None:
    path = tmp_path / "users.txt"
    rows = [("Alice", 30), ("Bob", 20)]
    to_txt(rows, path)
    assert path.read_text(encoding="utf-8") == ("Alice, 30\nBob, 20\n")
