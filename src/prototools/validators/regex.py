import re
from collections.abc import Sequence
from re import Pattern

from .base import Validator, ValidatorsException, error_value

RegexPattern = type(re.compile(""))


class RegexValidator(Validator):
    """Validate a value against a regular expression pattern.

    Args:
        value (str): The value to validate.
        regex (str | Pattern[str]): The regex pattern string or compiled
            ``Pattern`` object.
        flags (int): Regex compilation flags. Defaults to ``0``.
        blank (bool): If ``True``, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        allow_regex (Sequence[str | Pattern[str]] | None): Optional
            sequence of allowed patterns. Defaults to ``None``.
        block_regex (Sequence[str | Pattern[str] | tuple[str | Pattern[str], str]] | None):
            Optional blocked patterns or tuples of ``(pattern, custom_message)``.
            Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Example:
        >>> validator = RegexValidator("ABC-123", r"^[A-Z]{3}-\\d{3}$")
        >>> validator.validate()
        'ABC-123'
    """

    def __init__(
        self,
        value: str,
        regex: str | Pattern[str],
        *,
        flags: int = 0,
        blank: bool = False,
        strip: str | bool | None = None,
        allow_regex: Sequence[str | Pattern[str]] | None = None,
        block_regex: Sequence[str | Pattern[str] | tuple[str | Pattern[str], str]]
        | None = None,
        exc_msg: str | None = None,
        lang: str = "en",
    ) -> None:
        super().__init__(value, blank=blank, strip=strip, exc_msg=exc_msg, lang=lang)
        self.regex = regex
        self.flags = flags
        self.allow_regex = allow_regex
        self.block_regex = block_regex

    def validate_parameters(self) -> None:
        """Validate regex-specific parameters and compilation constraints.

        Raises:
            ValidatorsException: If regex, flags, allow_regex, or
            block_regex formats are invalid.
        """
        super().validate_parameters()
        if not isinstance(self.regex, (str, RegexPattern)):
            raise ValidatorsException("regex must be a string or regex object")
        if not isinstance(self.flags, int):
            raise ValidatorsException("flags argument must be an int")
        self._compile(self.regex, self.flags)
        self._validate_regex_sequence(self.allow_regex, "allow_regex")
        self._validate_regex_sequence(self.block_regex, "block_regex")

    def _compile(self, regex: str | Pattern[str], flags: int = 0) -> Pattern[str]:
        """Compile a regex or return an existing compiled pattern."""
        if isinstance(regex, RegexPattern):
            return regex
        try:
            return re.compile(regex, flags)
        except (re.error, TypeError) as exc:
            raise ValidatorsException(f"invalid regular expression: {exc}") from exc

    def _validate_regex_sequence(self, regexes: Sequence | None, name: str) -> None:
        """Validate an allow/block regex collection."""
        if regexes is None:
            return
        if isinstance(regexes, (str, bytes)) or not isinstance(regexes, Sequence):
            raise ValidatorsException(f"'{name}' argument must be a sequence")
        for item in regexes:
            regex = item
            if name == "block_regex" and isinstance(item, tuple):
                if len(item) != 2:
                    raise ValidatorsException(
                        "'block_regex' entries must contain regex and message"
                    )
                regex, message = item
                if not isinstance(message, str):
                    raise ValidatorsException("'block_regex' message must be a string")
            if not isinstance(regex, (str, RegexPattern)):
                raise ValidatorsException(
                    f"'{name}' entries must be strings or regex objects"
                )
            self._compile(regex)

    def _matches(self, regex: str | Pattern[str], value: str) -> bool:
        """Return whether regex matches anywhere in value."""
        return self._compile(regex).search(value) is not None

    def _check_allow_regex(self, value: str) -> None:
        """Ensure the value matches at least one allowed regex."""
        if self.allow_regex is None:
            return
        if not any(self._matches(regex, value) for regex in self.allow_regex):
            self.fail(
                f"{error_value(value)} does not match any of the allowed patterns."
            )

    def _check_block_regex(self, value: str) -> None:
        """Ensure the value does not match a blocked regex."""
        if self.block_regex is None:
            return
        for item in self.block_regex:
            if isinstance(item, tuple):
                regex, message = item
            else:
                regex = item
                message = "This response is invalid."
            if self._matches(regex, value):
                self.fail(message)

    def validate(self) -> str:
        """Validate and return the matched portion of the value.

        Returns:
            str: The matched string portion or a blank string.

        Raises:
            ValidationException: If the value fails regex matching or is
            blocked/disallowed.
        """
        self.validate_parameters()
        return_now, value = self.preprocess()
        if return_now:
            return value
        self._check_allow_regex(value)
        self._check_block_regex(value)
        pattern = self._compile(self.regex, self.flags)
        match = pattern.search(value)
        if match is None:
            self.fail(f"{error_value(value)} does not match the specified pattern.")
        assert match is not None
        return match.group()


def validate_regex(
    value: str,
    regex: str | Pattern[str],
    *,
    flags: int = 0,
    blank: bool = False,
    strip: str | bool | None = None,
    allow_regex: Sequence[str | Pattern[str]] | None = None,
    block_regex: Sequence[str | Pattern[str] | tuple[str | Pattern[str], str]]
    | None = None,
    exc_msg: str | None = None,
    lang: str = "en",
) -> str:
    """Validate a value against a regular expression conveniently.

    Args:
        value (str): The value to validate.
        regex (str | Pattern[str]): The regex pattern string or compiled
            pattern object.
        flags (int): Regex compilation flags. Defaults to ``0``.
        blank (bool): If True, a blank string will be accepted.
            Defaults to ``False``.
        strip (str | bool | None): Whitespace or character strip behavior.
            Defaults to ``None``.
        allow_regex (Sequence[str | Pattern[str]] | None): Optional
            sequence of allowed patterns. Defaults to ``None``.
        block_regex (Sequence[str | Pattern[str] | tuple[str | Pattern[str], str]] | None):
            Optional blocked patterns. Defaults to ``None``.
        exc_msg (str | None): Custom validation error message.
            Defaults to ``None``.
        lang (str): Language code. Defaults to ``"en"``.

    Returns:
        str: The matched string portion.

    Example:
        >>> validate_regex("User_123", r"^User_\\d+$")
        'User_123'
    """
    return RegexValidator(
        value,
        regex,
        flags=flags,
        blank=blank,
        strip=strip,
        allow_regex=allow_regex,
        block_regex=block_regex,
        exc_msg=exc_msg,
        lang=lang,
    ).validate()
