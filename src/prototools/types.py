from collections.abc import Callable, Sequence
from typing import Any, Literal

type ColorSpec = str | Callable[[str], str]

type InsetsSpec = int | Sequence[int]

type FuncType = Callable[..., Any]
type Decorator[**P, R] = Callable[[Callable[P, R]], Callable[P, R]]
type AnyDecorator = Callable[[Callable[..., Any]], Callable[..., Any]]


type JSON = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None
type RootType = dict[str, JSON] | list[JSON]
type DatabaseMode = Literal["dict", "list"]

type SQLiteValue = None | int | float | str | bytes
type Row = dict[str, Any]
