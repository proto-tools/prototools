from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Self

from ..core.constants import BORDER_WIDTH, GRID_OFFSET, HEIGHT, MARGIN, PADDING, WIDTH


def _validate_non_negative_int(value: object, name: str) -> int:
    """Ensure ``value`` is a non-negative ``int`` (and not a ``bool``)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}.")
    if value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}.")
    return value


@dataclass(slots=True)
class _Insets:
    """Spacing applied to the four sides of a component.

    Attributes:
        top (int): Top spacing.
        left (int): Left spacing.
        bottom (int): Bottom spacing.
        right (int): Right spacing.
    """

    left: int
    top: int
    right: int
    bottom: int

    def __post_init__(self) -> None:
        self.left = _validate_non_negative_int(self.left, "left")
        self.top = _validate_non_negative_int(self.top, "top")
        self.right = _validate_non_negative_int(self.right, "right")
        self.bottom = _validate_non_negative_int(self.bottom, "bottom")

    @classmethod
    def from_spec(cls, spec: int | Sequence[int]) -> Self:
        """Create an inset instance using CSS-like shorthand values.

        Supported formats:
            - 1 value: applied to all sides.
            - 2 values: (vertical, horizontal).
            - 4 values: (top, right, bottom, left).

        Args:
            spec (int | Sequence[int]): Inset specification.

        Raises:
            ValueError: If the sequence length is invalid.
            TypeError: If the specification type is unsupported.
        """
        if isinstance(spec, bool):
            raise TypeError("Invalid inset specification type: bool.")
        if isinstance(spec, int):
            v = _validate_non_negative_int(spec, "inset")
            return cls(left=v, top=v, right=v, bottom=v)
        if isinstance(spec, Sequence) and not isinstance(spec, (str, bytes)):
            values = [_validate_non_negative_int(item, "inset") for item in spec]
            if len(values) == 1:
                v = values[0]
                return cls(left=v, top=v, right=v, bottom=v)
            if len(values) == 2:
                v, h = values
                return cls(left=h, top=v, right=h, bottom=v)
            if len(values) == 4:
                top, right, bottom, left = spec
                return cls(left=left, top=top, right=right, bottom=bottom)
            raise ValueError(
                f"Invalid inset specification length: {len(values)}. "
                "Expected 1, 2, or 4 values."
            )
        raise TypeError(
            f"Invalid inset specification type: {type(spec).__name__}. "
            "Expected int or sequence of ints."
        )

    @property
    def horizontal(self) -> int:
        """Total spacing on the left and right sides."""
        return self.left + self.right

    @property
    def vertical(self) -> int:
        """Total spacing on the top and bottom sides."""
        return self.top + self.bottom

    def copy(self) -> Self:
        """Create a copy of this insets instance, preserving the subclass
        type.
        """
        return type(self)(
            left=self.left, top=self.top, right=self.right, bottom=self.bottom
        )


@dataclass(slots=True)
class Margin(_Insets):
    """Component other margin.

    Attributes:
        top (int): Top margin.
        left (int): Left margin.
        bottom (int): Bottom margin.
        right (int): Right margin.

    Examples:

        >>> margin = Margin.default()
        >>> margin.right
        2
        >>> margin.top
        1
    """

    @classmethod
    def default(cls) -> Margin:
        """Create the default margin."""
        return cls(**MARGIN)


@dataclass(slots=True)
class Padding(_Insets):
    """Component inner padding.

    Attributes:
        top (int): Top padding.
        left (int): Left padding.
        bottom (int): Bottom padding.
        right (int): Right padding.

    Examples:

        >>> padding = Padding.default()
        >>> padding.left
        2
        >>> padding.bottom
        1
    """

    @classmethod
    def default(cls) -> Padding:
        """Create the default padding."""
        return cls(**PADDING)


@dataclass(slots=True)
class Dimension:
    """Width and height of a component.

    Args:
        width (int): Width of the component, in columns. Defaults to
            ``WIDTH``.
        height (int): Height of the component, in rows. Defaults to
            ``HEIGHT``.

    Example:

        >>> dimension = Dimension()
        >>> dimension
        Dimension(width=80, height=40)
        >>> other = Dimension(40, 20)
        >>> other
        Dimension(width=40, height=20)
        >>> new = Dimension.from_dimension(other)
        >>> new
        Dimension(width=40, height=20)
    """

    width: int = WIDTH
    height: int = HEIGHT

    def __post_init__(self) -> None:
        self.width = _validate_non_negative_int(self.width, "width")
        self.height = _validate_non_negative_int(self.height, "height")

    @classmethod
    def from_dimension(cls, dimension: Dimension) -> Dimension:
        """Create a ``Dimension`` instance from another ``Dimension``."""
        return cls(width=dimension.width, height=dimension.height)

    def __str__(self) -> str:
        return f"{self.width}x{self.height}"

    def copy(self):
        """Create a copy of this instance."""
        return Dimension(width=self.width, height=self.height)


@dataclass(slots=True)
class Layout:
    """Geometry and spacing configuration for a component.

    Args:
        dimension (Dimension): Component Dimension. Defaults to a new
            ``Dimension``.
        margin (Margin): Component margin. Defaults to a default margin.
        padding (Padding): Component padding. Defaults to a default
            padding.

    Example:

        >>> layout = Layout()
        >>> layout.margin.left
        2
        >>> layout.padding.bottom
        1
    """

    dimension: Dimension = field(default_factory=Dimension)
    margin: Margin = field(default_factory=Margin.default)
    padding: Padding = field(default_factory=Padding.default)

    def set_margin(self, spec: int | Sequence[int]) -> None:
        """Set the margin using CSS-like shorthand notation.

        Args:
            spec (int | Sequence[int]): Margin specification (e.g.,
                ``1``, ``(1, 2)``, or ``(1, 1, 1, 1)``).
        """
        self.margin = Margin.from_spec(spec)

    def set_padding(self, spec: int | Sequence[int]) -> None:
        """Set the padding using CSS-like shorthand notation.

        Args:
            spec (int | Sequence[int]): Padding specification (e.g.,
                ``2``, ``(1, 2)``, or ``(1, 2, 1, 2)``).
        """
        self.padding = Padding.from_spec(spec)

    @property
    def outer_width(self) -> int:
        """Total width available for the component after subtracting
        external margins and the terminal grid adjustment offset.
        """
        return self.dimension.width - self.margin.horizontal - GRID_OFFSET

    @property
    def border_width(self) -> int:
        """Physical width occupied by the component, including its outer
        borders (equals the outer available width).
        """
        return self.outer_width

    @property
    def inner_width(self) -> int:
        """Available interior width between the left and right borders,
        excluding the vertical border characters (``|``).
        """
        return self.border_width - BORDER_WIDTH

    @property
    def content_width(self) -> int:
        """Width available for internal content after discounting the
        horizontal padding applied to both sides.
        """
        return self.inner_width - self.padding.horizontal

    def copy(self) -> Layout:
        """Create a copy of this instance."""
        return Layout(
            dimension=self.dimension.copy(),
            margin=self.margin.copy(),
            padding=self.padding.copy(),
        )
