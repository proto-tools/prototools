from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any, Protocol, TypeVar


class Comparable(Protocol):
    def __le__(self, other: object, /) -> bool: ...


VT = TypeVar("VT")


class RangeDict(dict[Any, VT]):
    """Dictionary mapping inclusive ``(start, end)`` ranges or keys to values.

    Example:
        Script::

            from prototools.models.rangedict import RangeDict

            table = RangeDict({
                (1, 4): "a",
                (5, 8): "b",
                (9, 12): "c",
            })

            print(table[3])   # a
            print(table[6])   # b
            print(table[11])  # c
    """

    def __init__(
        self,
        mapping: Mapping[Any, VT] | Iterable[tuple[Any, VT]] | None = None,
        /,
        **kwargs: VT,
    ) -> None:
        super().__init__()
        if mapping is not None:
            self.update(mapping)
        if kwargs:
            self.update(kwargs)

    def __missing__(self, key: Any) -> VT:
        for entry_key, value in self.items():
            if isinstance(entry_key, tuple) and len(entry_key) == 2:
                start, end = entry_key
                try:
                    if start <= key <= end:
                        return value
                except TypeError:
                    continue
        raise KeyError(f"{key!r} not found.")

    def __contains__(self, key: object) -> bool:
        if super().__contains__(key):
            return True
        try:
            self[key]
        except KeyError:
            return False
        return True

    def get(self, key: Any, default: VT | None = None) -> VT | None:  # type: ignore[override]
        try:
            return self[key]
        except KeyError:
            return default
