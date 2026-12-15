from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from ..colors.colorize import create_color
from ..core.constants import BORDER, BORDER_TYPE


@dataclass(slots=True)
class Border:
    """Component border.

    ========== =========
    Type       Character
    ========== =========
    ascii      ``+``
    borderless ``\u2800``
    dot        ``\u22c5``
    double     ``\u2554``
    heavy      ``\u250f``
    light      ``\u250c``
    rounded    ``\u256d``
    ========== =========

    Args:
        type (str): Type of border (``ascii``, ``borderless``, ``dot``,
            ``double``, ``heavy``, ``light``, ``rounded``).
            Defaults to ``light``.

    Example:

        >>> border = Border()
        >>> border.top_left
        '┌'
        >>> border = Border("ascii")
        >>> border.top_left
        '+'
        >>> border = Border("double")
        >>> border.set_style("heavy")
        >>> border.type
        'heavy'
    """

    type: str = "light"
    top_left: str = field(init=False, default="")
    top_right: str = field(init=False, default="")
    bottom_left: str = field(init=False, default="")
    bottom_right: str = field(init=False, default="")
    vertical: str = field(init=False, default="")
    vertical_left: str = field(init=False, default="")
    vertical_right: str = field(init=False, default="")
    horizontal: str = field(init=False, default="")
    horizontal_top: str = field(init=False, default="")
    horizontal_bottom: str = field(init=False, default="")
    intersection: str = field(init=False, default="")

    def __post_init__(self) -> None:
        self.set_style(self.type)

    def set_style(self, border_type: str) -> None:
        """Set the type of the border.

        Args:
            border_type (str): Type of border (``ascii``, ``borderless``,
                ``double``, ``heavy``, ``light``, ``rounded``). Defaults
                to ``light``.

        Raises:
            ValueError: If an invalid border type is provided.

        Example:

            >>> border = Border()
            >>> border.type
            'light'
            >>> border.set_style("ascii")
            >>> border.type
            'ascii'
        """
        if border_type not in BORDER_TYPE.values():
            raise ValueError(
                f"invalid border type: {border_type!r}; "
                f"expected one of: {', '.join(BORDER_TYPE.values())}"
            )
        self.type = border_type
        for attr, value in BORDER.items():
            setattr(self, attr, value[border_type])


@dataclass(slots=True)
class Style:
    """Visual appearance of a component.

    ``color`` is applied only to border characters.

    Args:
        border (Border): Component border. Defaults to a new ``Border``.
        color (Callable[[str], str]): Component border color. Defaults
            to ``None``.

    Example:

        >>> style = Style()
        >>> style.border.type
        'light'
    """

    border: Border = field(default_factory=Border)
    color: Callable[[str], str] | None = None

    def set_border(self, border: str = "light") -> None:
        """Set the style of the component's border.

        Args:
            border (str): The border type name. Defaults to ``"light"``.
        """
        self.border.set_style(border)

    def set_color(self, color: str | Callable[[str], str] | None) -> None:
        """Set the color used to render the component.

        Args:
            color (str | Callable[[str], str] | None): Color name,
                colorize callable, or ``None``.

        Raises:
            TypeError: If color is not a string, callable, or ``None``.
        """
        if color is None:
            self.color = None
        elif isinstance(color, str):
            self.color = create_color(fg=color)
        elif callable(color):
            self.color = color
        else:
            raise TypeError("color must be a string, callable, or None")

    def apply_color(self, value: str) -> str:
        """Apply the configured color to a value.

        Args:
            value (str): Text value to colorize.

        Returns:
            str: Colorized text value.
        """
        return self.color(value) if self.color else value

    def copy(self) -> Style:
        """Create a copy of this instance."""
        return Style(border=Border(self.border.type), color=self.color)
