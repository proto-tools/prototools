from collections.abc import Iterator
from typing import ClassVar, Self

import pytest

from prototools.inputs.custom import custom_input
from prototools.keyboard.base import Keyboard


class _StubKeyboard(Keyboard):
    BACKSPACE: ClassVar[tuple[str | bytes, ...]] = ("\x08", "\x7f", b"\x08", b"\x7f")
    _ENTER_KEYS: ClassVar[frozenset[str | bytes]] = frozenset(
        {"\r", b"\r", "\n", b"\n"}
    )
    _iterator: ClassVar[Iterator[str | bytes]]

    @classmethod
    def configure(cls, keys: list[str | bytes]) -> type[Self]:
        cls._iterator = iter(keys)
        return cls

    @classmethod
    def read(cls) -> str | bytes:
        return next(cls._iterator)

    @classmethod
    def is_enter(cls, key: str | bytes) -> bool:
        return key in cls._ENTER_KEYS


def test_custom_input_reads_text_and_returns_on_enter(
    capsys: pytest.CaptureFixture[str],
):
    kb = _StubKeyboard.configure(["1", "8", "\r"])
    result = custom_input("Age: ", " years old.", keyboard=kb)
    captured = capsys.readouterr()
    assert result == "18"
    assert "Age: 18  years old." in captured.out


def test_custom_input_handles_backspace_and_empty_backspace():
    kb = _StubKeyboard.configure(["\x7f", "a", "b", "c", "\x7f", "d", "\r"])
    result = custom_input("> ", "<", keyboard=kb)
    assert result == "abd"


def test_custom_input_decodes_bytes_and_ignores_invalid_utf8():
    kb = _StubKeyboard.configure([b"H", b"\xff\xfe", b"o", b"l", b"a", b"\r"])
    result = custom_input("", "", keyboard=kb)
    assert result == "Hola"


def test_custom_input_ignores_non_printable_characters():
    kb = _StubKeyboard.configure(["\x00", "o", "\x1b", "k", "\r"])
    result = custom_input("Status: ", "!", keyboard=kb)
    assert result == "ok"


def test_custom_input_renders_prefix_and_suffix_with_space_gap(
    capsys: pytest.CaptureFixture[str],
):
    kb = _StubKeyboard.configure(["x", "\r"])
    custom_input("Pre:", ":Post", keyboard=kb)
    captured = capsys.readouterr()
    assert "Pre: :Post" in captured.out
    assert "Pre:x :Post" in captured.out


def test_custom_input_stops_when_key_stream_ends():
    kb = _StubKeyboard.configure(["a", "b"])
    with pytest.raises(StopIteration):
        custom_input(keyboard=kb)
