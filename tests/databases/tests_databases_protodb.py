from pathlib import Path

import pytest

from prototools.databases.protodb import ProtoDB


def test_init_adds_pdb_suffix(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    assert db.filename == tmp_path / "users.pdb"


def test_init_keeps_pdb_suffix(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users.pdb")
    assert db.filename == tmp_path / "users.pdb"


def test_invalid_mode_raises_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        ProtoDB(tmp_path / "invalid", mode="invalid_mode")  # type: ignore[arg-type]


def test_properties(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users", mode="dict")
    assert db.path == tmp_path / "users.pdb"
    assert db.absolute_path == (tmp_path / "users.pdb").absolute()
    assert db.is_dict is True
    assert db.is_list is False
    db_list = ProtoDB(tmp_path / "songs", mode="list")
    assert db_list.is_dict is False
    assert db_list.is_list is True


def test_missing_database_starts_empty(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    assert db.get_all() == {}
    assert len(db) == 0


def test_set_and_get(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", {"name": "Alice"})
    assert db.get("1") == {"name": "Alice"}


def test_set_replaces_existing_value(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", "Alice")
    db.set("1", "Bob")
    assert db.get("1") == "Bob"
    assert len(db) == 1


def test_set_persists_data(tmp_path: Path) -> None:
    path = tmp_path / "users"
    db = ProtoDB(path)
    db.set("1", {"name": "Alice"})
    db = ProtoDB(path)
    assert db.get("1") == {"name": "Alice"}


def test_update(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.update({"1": "Alice", "2": "Bob"})
    assert db.get_all() == {"1": "Alice", "2": "Bob"}


def test_update_replaces_existing_values(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", "Alice")
    db.update({"1": "Bob", "2": "Charlie"})
    assert db.get_all() == {"1": "Bob", "2": "Charlie"}


def test_delete(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", "Alice")
    db.delete("1")
    assert "1" not in db
    assert len(db) == 0


def test_delete_missing_key_does_nothing(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.delete("missing")
    assert db.get_all() == {}


def test_get_returns_default(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    assert db.get("missing") is None
    assert db.get("missing", "default") == "default"


def test_get_existing_key_ignores_default(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", "Alice")
    assert db.get("1", "default") == "Alice"


def test_get_all_returns_copy(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", "Alice")
    data = db.get_all()
    data["2"] = "Bob"
    assert db.get_all() == {"1": "Alice"}


def test_keys(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.update({"1": "Alice", "2": "Bob"})
    assert db.keys() == ["1", "2"]


def test_values(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.update({"1": "Alice", "2": "Bob"})
    assert db.values() == ["Alice", "Bob"]


def test_search(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.update({"user:1": "Alice", "user:2": "Bob", "admin:1": "Charlie"})
    assert list(db.search("user")) == ["Alice", "Bob"]


def test_search_with_no_matches(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.update({"user:1": "Alice", "user:2": "Bob"})
    assert list(db.search("admin")) == []


def test_clear(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.update({"1": "Alice", "2": "Bob"})
    db.clear()
    assert db.get_all() == {}
    assert len(db) == 0


def test_contains(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", "Alice")
    assert "1" in db
    assert "2" not in db


def test_len(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    assert len(db) == 0
    db.set("1", "Alice")
    db.set("2", "Bob")
    assert len(db) == 2


def test_getitem(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db.set("1", "Alice")
    assert db["1"] == "Alice"


def test_getitem_missing_key_raises_key_error(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    with pytest.raises(KeyError):
        db["missing"]


def test_setitem(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db["1"] = "Alice"
    assert db["1"] == "Alice"


def test_delitem(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    db["1"] = "Alice"
    del db["1"]
    assert "1" not in db


def test_delitem_missing_key_does_not_raise(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "users")
    del db["missing"]
    assert len(db) == 0


def test_reload(tmp_path: Path) -> None:
    path = tmp_path / "users"
    db = ProtoDB(path)
    db.set("1", "Alice")
    db._data["2"] = "Bob"  # type: ignore[index]
    db.reload()
    assert db.get("1") == "Alice"
    assert db.get("2") is None


def test_list_mode_operations(tmp_path: Path) -> None:
    db = ProtoDB(tmp_path / "songs", mode="list")
    assert db.get_list() == []
    db.append({"title": "The Extremist"})
    db.extend([{"title": "Scarified"}])
    assert len(db) == 2
    assert db[0] == {"title": "The Extremist"}
    db.insert(0, {"title": "Tender Surrender"})
    assert db[0] == {"title": "Tender Surrender"}
    popped = db.pop(0)
    assert popped == {"title": "Tender Surrender"}
    db.remove({"title": "Scarified"})
    assert len(db) == 1
    assert {"title": "The Extremist"} in db  # type: ignore[reportOperatorIssue]


def test_invalid_json_starts_empty(tmp_path: Path) -> None:
    path = tmp_path / "users.pdb"
    path.write_text("{invalid json", encoding="utf-8")
    db = ProtoDB(path)
    assert db.get_all() == {}


def test_empty_json_starts_empty(tmp_path: Path) -> None:
    path = tmp_path / "users.pdb"
    path.write_text("", encoding="utf-8")
    db = ProtoDB(path)
    assert db.get_all() == {}


def test_non_object_json_starts_empty(tmp_path: Path) -> None:
    path = tmp_path / "users.pdb"
    path.write_text('["Alice", "Bob"]', encoding="utf-8")
    db = ProtoDB(path)
    assert db.get_all() == {}


def test_loads_existing_json_object(tmp_path: Path) -> None:
    path = tmp_path / "users.pdb"
    path.write_text('{"1": {"name": "Alice"}, "2": 42}', encoding="utf-8")
    db = ProtoDB(path)
    assert db.get("1") == {"name": "Alice"}
    assert db.get("2") == 42


def test_loads_existing_json_array_auto_detects_list_mode(tmp_path: Path) -> None:
    path = tmp_path / "songs.pdb"
    path.write_text('[{"title": "Song 1"}]', encoding="utf-8")
    db = ProtoDB(path)
    assert db.mode == "list"
    assert db[0] == {"title": "Song 1"}


def test_type_errors_on_mismatched_operations(tmp_path: Path) -> None:
    db_dict = ProtoDB(tmp_path / "dict_db", mode="dict")
    db_list = ProtoDB(tmp_path / "list_db", mode="list")
    with pytest.raises(TypeError):
        db_dict.append("test")
    with pytest.raises(TypeError):
        db_dict[0] = "test"  # type: ignore[index]
    with pytest.raises(TypeError):
        db_list.set("key", "val")
    with pytest.raises(TypeError):
        db_list["key"] = "val"  # type: ignore[index]
