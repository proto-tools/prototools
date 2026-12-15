import warnings
from collections import deque
from collections.abc import Callable, Generator, Iterable, Iterator, Sequence
from itertools import chain, filterfalse, tee, zip_longest
from typing import Any, TypeVar

T = TypeVar("T")


def chunker[T](sequence: Sequence[T], size: int) -> Generator[Sequence[T], None, None]:
    """Simple chunker that slices a sequence into segments of a given
    size.

    Args:
        sequence (Sequence[T]): Sequence to be chunked.
        size (int): Size of each chunk.

    Returns:
        Generator[Sequence[T], None, None]: A generator yielding
        sequence chunks.

    Raises:
        ValueError: If size is less than ``1``.

    Example:

        >>> list(chunker(list(range(10)), 3))
        [[0, 1, 2], [3, 4, 5], [6, 7, 8], [9]]
    """
    return (sequence[pos : pos + size] for pos in range(0, len(sequence), size))


def pairs[T](iterable: Iterable[T]) -> Iterator[tuple[T, T]]:
    """Return overlapping pairs from an iterable:
    (s0, s1), (s1, s2), (s2, s3), ...

    Args:
        iterable (Iterable[T]): Iterable elements to pair up.

    Returns:
        Iterator[tuple[T, T]]: An iterator yielding tuples of adjacent
        pairs.

    Example:

        >>> list(pairs([1, 2, 3, 4]))
        [(1, 2), (2, 3), (3, 4)]
    """
    a, b = tee(iterable)
    next(b, None)
    return zip(a, b)


def tail[T](n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Return an iterator over the last ``n`` items of ``iterable``.

    Args:
        n (int): Number of trailing items to return.
        iterable (Iterable[T]): Iterable to process.

    Returns:
        Iterator[T]: An iterator over the last ``n`` elements.

    Example:

        >>> t = tail(3, 'ABCDEFG')
        >>> list(t)
        ['E', 'F', 'G']
    """
    return iter(deque(iterable, maxlen=n))


def flatten[T](list_of_lists: Iterable[Iterable[T]]) -> Iterator[T]:
    """Return an iterator flattening one level of nesting in a list of
    lists.

    Args:
        list_of_lists (Iterable[Iterable[T]]): Nested iterable
            structure.

    Returns:
        Iterator[T]: A flattened iterator of elements.

    Example:

        >>> list(flatten([[0, 1], [2, 3]]))
        [0, 1, 2, 3]
    """
    return chain.from_iterable(list_of_lists)


def grouper[T](
    iterable: Iterable[T], n: int, fillvalue: Any = None
) -> Iterator[tuple[T, ...]]:
    """Collect data into fixed-length chunks or blocks.

    Args:
        iterable (Iterable[T]): Iterable to group.
        n (int): Size of each group block.
        fillvalue (Any): Value to pad missing entries if the iterable
            length is not a multiple of ``n``. Defaults to ``None``.

    Returns:
        Iterator[tuple[T, ...]]: An iterator yielding fixed-length
        tuples.

    Raises:
        ValueError: If ``n`` is less than ``1``.

    Example:

        >>> list(grouper('ABCDEFG', 3, 'x'))
        [('A', 'B', 'C'), ('D', 'E', 'F'), ('G', 'x', 'x')]
    """
    if isinstance(iterable, int):
        warnings.warn("grouper expects iterable as first parameter", DeprecationWarning)
        n, iterable = iterable, n  # type: ignore[assigment]
    if n < 1:
        raise ValueError("'n' must be at least 1")
    args = [iter(iterable)] * n
    return zip_longest(*args, fillvalue=fillvalue)


def partition[T](
    pred: Callable[[T], bool], iterable: Iterable[T]
) -> tuple[Iterator[T], Iterator[T]]:
    """Use a predicate to partition entries into false entries and
    true entries.

    Args:
        pred (Callable[[T], bool]): Predicate function to evaluate
            elements.
        iterable (Iterable[T]): Iterable elements to partition.

    Returns:
        tuple[Iterator[T], Iterator[T]]: A tuple containing two
        iterators: (false_elements, true_elements).

    Example:
        >>> falses, trues = partition(lambda x: x % 2 != 0, range(10))
        >>> list(falses)
        [0, 2, 4, 6, 8]
        >>> list(trues)
        [1, 3, 5, 7, 9]
    """
    t1, t2 = tee(iterable)
    return filterfalse(pred, t1), filter(pred, t2)


def grid(
    iterable: Iterable[Any],
    group: int,
    function: Callable[[Any], Any] | None = str,
    reversed: bool = True,
) -> list[tuple[Any]]:
    """Generates a grid.

    Args:
        iterable (Iterable[Any]): Iterable.
        group (int): Group size.
        function (Callable[[Any], Any] | None, optional): Function to
            apply to each element. Defaults to ``str``.
        reversed (bool, optional): If ``True``, the grid is reversed.
            Defaults to ``True``.

    Returns:
        list[list[Any]]: Grid.

    Example:

        >>> grid(range(1, 10), 3)
        [('7', '8', '9'), ('4', '5', '6'), ('1', '2', '3')]
    """
    mapped = map(function, iterable) if function is not None else iterable
    grid = list(grouper(mapped, group))
    if reversed:
        grid.reverse()
    return grid
