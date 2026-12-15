import re
from re import Pattern
from typing import Final

HEIGHT: Final[int] = 40
WIDTH: Final[int] = 80
TERMINAL_WIDTH: Final[int] = 47

ORNATE_CONTENT_OFFSET: Final[int] = 10
ORNATE_EMPTY_LINE_OFFSET: Final[int] = 6
ORNATE_CONTENT_SPACING: Final[int] = 2

ABC: Final[str] = "abcdefghijklmnñopqrstuvwxyz"
ABC123: Final[str] = "abcdefghijklmnñopqrstuvwxyz1234567890"

ANSI_ESCAPE: Final[Pattern[str]] = re.compile(r"\x1b\[[;\d]*[A-Za-z]")
ANSI_RE: Final[Pattern[str]] = re.compile(r"\x1b\[[0-9;]*m")

EMAIL_REGEX: Final[Pattern[str]] = re.compile(
    r"(^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$)"
)
URL_REGEX: Final[Pattern[str]] = re.compile(
    r"""(http(s)?:\/\/.)?(www\.)?[-a-zA-Z0-9@:%._\+~#=]{2,256}\.[a-z]{2,6}\b([-a-zA-Z0-9@:%_\+.~#?&//=]*)"""
)
NUMBER_REGEX: Final[Pattern[str]] = re.compile(
    r"[-+]?\d*\.?\d+|[-+]?\d+"  # r"[-+]?\d*\.\d+|\d+" #r'\d+(?:\.\d+)?'
)
ROMAN_REGEX: Final[Pattern[str]] = re.compile(
    """
    ^M{0,3}
    (CM|CD|D?C{0,3})?
    (XC|XL|L?X{0,3})?
    (IX|IV|V?I{0,3})?$
""",
    re.VERBOSE,
)

DIAS: Final[tuple[str, ...]] = (
    "lunes",
    "martes",
    "miércoles",
    "jueves",
    "viernes",
    "sábado",
    "domingo",
)
DAYS: Final[tuple[str, ...]] = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)
MESES: Final[tuple[str, ...]] = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
MONTHS: Final[tuple[str, ...]] = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

BORDER_WIDTH: Final[int] = 2
GRID_OFFSET: Final[int] = 1
BORDER_TYPE: Final[dict[int, str]] = {
    0: "ascii",
    1: "borderless",
    2: "dot",
    3: "double",
    4: "heavy",
    5: "light",
    6: "rounded",
}
MARGIN: Final[dict[str, int]] = {"left": 2, "right": 2, "top": 1, "bottom": 1}
PADDING: Final[dict[str, int]] = {"left": 2, "right": 2, "top": 1, "bottom": 1}

BORDER: Final[dict[str, dict[str, str]]] = {
    "top_left": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2554",
        "heavy": "\u250f",
        "light": "\u250c",
        "rounded": "\u256d",
    },
    "top_right": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2557",
        "heavy": "\u2513",
        "light": "\u2510",
        "rounded": "\u256e",
    },
    "bottom_left": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u255a",
        "heavy": "\u2517",
        "light": "\u2514",
        "rounded": "\u2570",
    },
    "bottom_right": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u255d",
        "heavy": "\u251b",
        "light": "\u2518",
        "rounded": "\u256f",
    },
    "vertical": {
        "ascii": "|",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2551",
        "heavy": "\u2503",
        "light": "\u2502",
        "rounded": "\u2502",
    },
    "vertical_left": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2560",
        "heavy": "\u2523",
        "light": "\u251c",
        "rounded": "\u251c",
    },
    "vertical_right": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2563",
        "heavy": "\u252b",
        "light": "\u2524",
        "rounded": "\u2524",
    },
    "horizontal": {
        "ascii": "-",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2550",
        "heavy": "\u2501",
        "light": "\u2500",
        "rounded": "\u2500",
    },
    "horizontal_top": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2566",
        "heavy": "\u2533",
        "light": "\u252c",
        "rounded": "\u252c",
    },
    "horizontal_bottom": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u2569",
        "heavy": "\u253b",
        "light": "\u2534",
        "rounded": "\u2500",
    },
    "intersection": {
        "ascii": "+",
        "borderless": " ",
        "dot": "\u22c5",
        "double": "\u256c",
        "heavy": "\u254b",
        "light": "\u253c",
        "rounded": "\u253c",
    },
}
