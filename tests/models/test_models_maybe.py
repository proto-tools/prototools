import pytest

from prototools.models.maybe import EmptyMaybeError, Maybe


def test_initialization_with_value() -> None:
    """Verify that Maybe initializes correctly with a valid value."""
    maybe = Maybe(42)
    assert maybe.contains_value is True
    assert maybe.value == 42
    assert str(maybe) == "42"
    assert repr(maybe) == "Maybe(42)"


def test_initialization_with_none() -> None:
    """Verify that Maybe handles None correctly during initialization."""
    maybe = Maybe(None)
    assert maybe.contains_value is False
    assert maybe.value is None
    assert str(maybe) == "Nothing"
    assert repr(maybe) == "Maybe.nothing()"


def test_nothing_factory() -> None:
    """Verify that Maybe.nothing() creates an empty instance."""
    maybe = Maybe.nothing()
    assert maybe.contains_value is False
    assert maybe.value is None
    assert str(maybe) == "Nothing"


def test_of_factory() -> None:
    """Verify that Maybe.of() wraps values and handles None safely."""
    maybe_val = Maybe.of(100)
    assert maybe_val.contains_value is True
    assert maybe_val.value == 100

    maybe_none = Maybe.of(None)
    assert maybe_none.contains_value is False
    assert maybe_none.value is None


def test_unwrap_success() -> None:
    """Verify that unwrap() returns the inner value when present."""
    maybe = Maybe("hello")
    assert maybe.unwrap() == "hello"


def test_unwrap_raises_error() -> None:
    """Verify that unwrap() raises EmptyMaybeError when empty."""
    maybe = Maybe.nothing()
    with pytest.raises(EmptyMaybeError, match="Attempted to unwrap"):
        maybe.unwrap()


def test_get_with_value() -> None:
    """Verify that get() returns the value if present, ignoring the
    default.
    """
    maybe = Maybe(5)
    assert maybe.get(default=10) == 5


def test_get_with_empty() -> None:
    """Verify that get() returns the default fallback when empty."""
    maybe = Maybe.nothing()
    assert maybe.get(default=42) == 42
    assert maybe.get() is None


def test_bind_and_pipe_operator() -> None:
    """Verify functional chaining using bind() and the pipe operator
    (__or__).
    """
    f = lambda x: x + 3
    result1 = Maybe(2).bind(f).bind(f)
    assert result1.unwrap() == 8
    result2 = Maybe(2) | f | f
    assert result2.unwrap() == 8


def test_bind_with_exception_in_function() -> None:
    """Verify that exceptions inside bound functions are safely caught
    and return Nothing.
    """
    f = lambda x: x / 0
    result = Maybe(10) | f
    assert result.contains_value is False
    assert str(result) == "Nothing"


def test_bind_on_empty_instance() -> None:
    """Verify that binding on an empty Maybe bypasses the function and
    returns Nothing.
    """
    f = lambda x: x + 5
    result = Maybe.nothing() | f
    assert result.contains_value is False
