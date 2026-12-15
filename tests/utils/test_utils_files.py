import json
from typing import cast

import pytest

from prototools.utils.files import ReadMode, get_data


def test_get_data_lines(tmp_path):
    path = tmp_path / "data.txt"
    path.write_text("line 1\nline 2\nline 3\n", encoding="utf-8")
    result = get_data(path)
    assert result == ["line 1", "line 2", "line 3"]


def test_get_data_lines_without_trailing_newline(tmp_path):
    path = tmp_path / "data.txt"
    path.write_text("line 1\nline 2", encoding="utf-8")
    result = get_data(path, mode="lines")
    assert result == ["line 1", "line 2"]


def test_get_data_text(tmp_path):
    path = tmp_path / "data.txt"
    content = "line 1\nline 2\nline 3\n"
    path.write_text(content, encoding="utf-8")
    result = get_data(path, mode="text")
    assert result == content


def test_get_data_json_object(tmp_path):
    path = tmp_path / "data.json"
    data = {"name": "Alice", "age": 30, "active": True}
    path.write_text(json.dumps(data), encoding="utf-8")
    result = get_data(path, mode="json")
    assert result == data


def test_get_data_json_list(tmp_path):
    path = tmp_path / "songs.json"
    data = [
        {
            "title": "The Extremist",
            "artist": "Joe Satriani",
            "duration": 3.43,
        },
        {
            "title": "Far Beyond the Sun",
            "artist": "Yngwie Malmsteen",
            "duration": 5.25,
        },
    ]
    path.write_text(json.dumps(data), encoding="utf-8")
    result = get_data(path, mode="json")
    assert result == data


def test_get_data_accepts_string_path(tmp_path):
    path = tmp_path / "data.txt"
    path.write_text("Hello", encoding="utf-8")
    result = get_data(str(path), mode="text")
    assert result == "Hello"


def test_get_data_custom_encoding(tmp_path):
    path = tmp_path / "data.txt"
    content = "canción, corazón, Perú"
    path.write_text(content, encoding="utf-8")
    result = get_data(path, mode="text", encoding="utf-8")
    assert result == content


def test_get_data_empty_file_lines(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    result = get_data(path, mode="lines")
    assert result == []


def test_get_data_empty_file_text(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    result = get_data(path, mode="text")
    assert result == ""


def test_get_data_invalid_mode(tmp_path):
    path = tmp_path / "data.txt"
    path.write_text("content", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported mode"):
        get_data(path, mode=cast(ReadMode, "invalid"))


def test_get_data_missing_file(tmp_path):
    path = tmp_path / "missing.txt"
    with pytest.raises(FileNotFoundError):
        get_data(path)


def test_get_data_directory(tmp_path):
    path = tmp_path / "directory"
    path.mkdir()
    with pytest.raises(IsADirectoryError):
        get_data(path)


def test_get_data_invalid_json(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text('{"name": "Alice"', encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        get_data(path, mode="json")
