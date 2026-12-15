from importlib.metadata import PackageNotFoundError, version

from .core.constants import (
    ABC,
    ABC123,
    DAYS,
    DIAS,
    EMAIL_REGEX,
    MESES,
    MONTHS,
    NUMBER_REGEX,
    ROMAN_REGEX,
    URL_REGEX,
)

try:
    __version__ = version("prototools")
except PackageNotFoundError:
    __version__ = "0.0.0"

__all__ = [
    "ABC",
    "ABC123",
    "DAYS",
    "DIAS",
    "EMAIL_REGEX",
    "MESES",
    "MONTHS",
    "NUMBER_REGEX",
    "ROMAN_REGEX",
    "URL_REGEX",
]
