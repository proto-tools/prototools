import timeit
from collections.abc import Callable, Mapping, Sequence
from typing import Any


def _(s: str, lang: str = "en") -> str:
    """Translate a string to another language.

    Args:
        s (str): String to be translated.
        lang (str, optional): Language to be translated. Defaults
            to ``en``.

    Returns:
        str: Translated string.
    """
    if lang not in ("en", "es"):
        lang = "en"
    spanish = {
        "Continue? (y/n)": "Continuar? (s/n)",
        "y": "s",
        "took": "tardó",
        "secs": "s",
    }
    if lang == "es":
        return spanish.get(s, s)
    else:
        return s


def _get_function_name(func: Callable[..., Any]) -> str:
    """Return a callable's name.

    Args:
        func (Callable[..., Any]): The target function.

    Returns:
        str: The function name or ``unknown_function``.
    """
    return getattr(func, "__name__", "unknown_function")


def _normalize_functions(
    functions: Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]],
) -> list[tuple[str, Callable[..., Any]]]:
    """Normalize functions into (name, callable) pairs.

    Args:
        functions (Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]]):
            Collection or mapping of functions.

    Returns:
        list[tuple[str, Callable[..., Any]]]: List of name-callable pairs.
    """
    if isinstance(functions, Mapping):
        return list(functions.items())
    return [(_get_function_name(func), func) for func in functions]


def _format_arguments(args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
    """Format positional and keyword arguments for a function call.

    Args:
        args (tuple[Any, ...]): Positional arguments tuple.
        kwargs (dict[str, Any]): Keyword arguments dictionary.

    Returns:
        str: Formatted string representing the call arguments.
    """
    positional = ", ".join(repr(arg) for arg in args)
    keyword = ", ".join(f"{key}={value!r}" for key, value in kwargs.items())
    arguments = ", ".join(part for part in (positional, keyword) if part)
    return f"({arguments})"


def _time_callable(
    func: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any], number: int
) -> float:
    """Time a callable directly using timeit.Timer.

    Args:
        func (Callable[..., Any]): Function to execute.
        args (tuple[Any, ...]): Positional arguments.
        kwargs (dict[str, Any]): Keyword arguments.
        number (int): Number of iterations.

    Returns:
        float: Elapsed time in seconds.
    """
    timer = timeit.Timer(lambda: func(*args, **kwargs))
    return timer.timeit(number=number)


def _time_stmt(
    stmt: str, setup: str, globals: dict[str, Any] | None, number: int
) -> float:
    """Time a statement using ``timeit.timeit``.

    Args:
        stmt (str): Statement to execute.
        setup (str): Setup statement.
        globals (dict[str, Any] | None): Global namespace dictionary.
        number (int): Number of iterations.

    Returns:
        float: Elapsed time in seconds.
    """
    return timeit.timeit(setup=setup, stmt=stmt, number=number, globals=globals)


def _print_timing(name: str, elapsed: float, lang: str) -> None:
    """Print a formatted timing result.

    Args:
        name (str): Name of the benchmarked function.
        elapsed (float): Elapsed time in seconds.
        lang (str): Language for output formatting.
    """
    print(f"'{name}' {_('took', lang=lang)} {elapsed:.6f} {_('secs', lang=lang)}")


def time_functions(
    functions: Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]],
    args: tuple[Any, ...] | None = None,
    kwargs: dict[str, Any] | None = None,
    number: int = 1_000_000,
    lang: str = "en",
) -> None:
    """Time functions by passing callables directly to ``timeit.Timer``.

    Args:
        functions (Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]]):
            Functions to be timed. Can be a list of functions or a
            dictionary with function names as keys.
        args (tuple[Any, ...] | None): Positional arguments to pass
            to the functions. Defaults to ``None``.
        kwargs (dict[str, Any] | None): Keyword arguments to pass to
            the functions. Defaults to ``None``.
        number (int): Number of iterations for timing.
            Defaults to ``1,000,000``.
        lang (str): Language for the output. Defaults to ``en``.

    Example:
        Script::

            def f(n: int) -> list[int]:
                return [x for x in range(n)]


            def g(n: int) -> list[int]:
                r = []
                for x in range(n):
                    r.append(x)
                return r


            if __name__ == "__main__":
                time_functions([f, g], args=(100,))

        Output::

            'f' took 0.255712 secs
            'g' took 0.421514 secs

    """
    call_args = args or ()
    call_kwargs = kwargs or {}
    for name, func in _normalize_functions(functions):
        elapsed = _time_callable(
            func=func, args=call_args, kwargs=call_kwargs, number=number
        )
        _print_timing(name, elapsed, lang)


def time_functions_globals(
    functions: Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]],
    args: tuple[Any, ...] | None = None,
    kwargs: dict[str, Any] | None = None,
    setup: str = "",
    globals: dict[str, Any] | None = None,
    number: int = 1_000_000,
    lang: str = "en",
) -> None:
    """Time functions using timeit.timeit with setup and globals.

    Args:
        functions (Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]]):
            Functions to be timed. Can be a list/tuple of functions or a
            dictionary with function names as keys.
        args (tuple[Any, ...] | None): Positional arguments. Defaults
            to ``None``.
        kwargs (dict[str, Any] | None): Keyword arguments. Defaults to
            ``None``.
        setup (str): Setup code for necessary imports.
            Defaults to an empty string.
        globals (dict[str, Any] | None): Global namespace. Defaults to
            ``None``.
        number (int): Number of iterations for timing.
            Defaults to ``1,000,000``.
        lang (str): Language for the output. Defaults to ``en``.

    Example:
        Script::

            def f(n: int) -> list[int]:
                return [x for x in range(n)]


            def g(n: int) -> list[int]:
                r = []
                for x in range(n):
                    r.append(x)
                return r


            if __name__ == "__main__":
                time_functions_globals([f, g], args=(100,), globals=globals())

        Output::

            'f' took 0.255712 secs
            'g' took 0.421514 secs
    """
    call_args = args or ()
    call_kwargs = kwargs or {}
    formatted_args = _format_arguments(call_args, call_kwargs)
    for name, _ in _normalize_functions(functions):
        stmt = f"{name}{formatted_args}"
        elapsed = _time_stmt(stmt=stmt, setup=setup, globals=globals, number=number)
        _print_timing(name, elapsed, lang)


def time_functions_custom(
    functions: Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]],
    args: tuple[Any, ...] = (),
    setup: str = "",
    globals: dict[str, Any] | None = None,
    number: int = 1_000_000,
    lang: str = "en",
) -> None:
    """Time functions using custom argument formatting.

    Args:
        functions (Sequence[Callable[..., Any]] | Mapping[str, Callable[..., Any]]):
            Functions to be timed. Can be a list/tuple of functions or a
            dictionary with function names as keys.
        args (tuple[Any, ...]): Arguments for the functions. Defaults to ().
        setup (str): Setup code to import needed modules. Defaults to
            empty string.
        globals (dict[str, Any] | None): Current global namespace.
            Defaults to ``None``.
        number (int): Number of iterations. Defaults to ``1,000,000``.
        lang (str): Establish the language. Defaults to ``en``.

    Example:
        Script::

            def f(n: int) -> list[int]:
                return [x for x in range(n)]


            def g(n: int) -> list[int]:
                r = []
                for x in range(n):
                    r.append(x)
                return r


            if __name__ == "__main__":
                fs = {"f": f, "g": g}
                time_functions_custom(fs, args=(100,), globals=globals())

        Output::

            'f' took 2.2157 secs
            'g' took 6.7192 secs

    """
    formatted_args = _format_arguments(args, {})
    for name, _ in _normalize_functions(functions):
        stmt = f"{name}{formatted_args}"
        elapsed = _time_stmt(stmt=stmt, setup=setup, globals=globals, number=number)
        _print_timing(name, elapsed, lang)
