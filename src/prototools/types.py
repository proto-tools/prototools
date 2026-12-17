"""Shared type definitions for Prototools.

This module centralizes reusable type aliases used across the package.

Type aliases are intentionally kept independent of application modules
to prevent circular imports and keep the dependency graph lightweight.
"""

from collections.abc import Callable, Sequence
from typing import Any, Literal

type ColorSpec = str | Callable[[str], str]
"""Color specification accepted by formatting functions.

Can be a color name, ANSI code, or a callable that applies formatting.
"""

type Colorizer = Callable[[str], str] | None
"""Optional function that transforms plain text into formatted text."""

type InsetsSpec = int | Sequence[int]
"""Spacing specification.

Supports:
- A single integer for all sides.
- Two integers for vertical and horizontal spacing.
- Four integers for top, right, bottom, and left spacing.
"""

type FuncType = Callable[..., Any]
"""Generic callable with arbitrary arguments and return value."""

type Decorator[**P, R] = Callable[[Callable[P, R]], Callable[P, R]]
"""Type of a decorator that preserves the signature and return type."""

type AnyDecorator = Callable[[Callable[..., Any]], Callable[..., Any]]
"""Decorator that accepts and returns an arbitrary callable."""

type JSON = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None
"""Recursive JSON-compatible value.

Represents any valid JSON value, including nested objects and arrays.
"""

type RootType = dict[str, JSON] | list[JSON]
"""Top-level JSON object or array."""

type DatabaseMode = Literal["dict", "list"]
"""Supported database result representation modes."""

type SQLiteValue = None | int | float | str | bytes
"""Python values supported by SQLite parameters and results."""

type Row = dict[str, Any]
"""Database row represented as a dictionary of column names and values."""

type Matrix[T] = list[list[T]]
"""Two-dimensional grid containing elements of the same type."""

type ControllerFactory = Callable[..., Any]
"""Factory callable responsible for creating a controller."""

type ViewType = Any
"""View object managed by an MVC controller."""

type MvcPair = tuple[ControllerFactory, ViewType]
"""Pair containing a controller factory and its associated view."""
