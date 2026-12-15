from __future__ import annotations

import time
import warnings
from collections.abc import Callable, Sequence
from functools import update_wrapper, wraps
from typing import Any, cast, overload

from prototools.colors.colorize import create_color
from prototools.components.style import Border

type FuncType = Callable[..., Any]
type Decorator[**P, R] = Callable[[Callable[P, R]], Callable[P, R]]
type AnyDecorator = Callable[[Callable[..., Any]], Callable[..., Any]]


PLUGINS: dict[str, FuncType] = {}


class RetryableError(Exception):
    """Exception used to indicate that an operation may be retried.

    :func:`retry` catches this exception by default. Other exceptions
    are allowed to propagate unless explicitly included through the
    ``exceptions`` argument.

    Example::

        @retry(tries=3)
        def fetch() -> str:
            if not ready():
                raise RetryableError("Service is not ready")
            return "OK"
    """


class counter[**P, R]:
    """Count how many times a callable has been invoked.

    ``counter`` can be used directly as a decorator. The invocation
    count belongs to the decorator instance and therefore persists
    between calls.

    Args:
        function (Callable[P, R]): Callable to decorate.

    Example::

        @counter
        def update() -> None:
            print("Updated!")


        update()
        update()
        assert update.calls == 2
    """

    function: Callable[P, R]
    calls: int

    def __init__(self, function: Callable[P, R]) -> None:
        self.function = function
        self.calls = 0
        update_wrapper(self, function)

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R:
        """Invoke the wrapped callable and increment its call counter.

        Args:
            *args (P.args): Positional arguments passed to the callable.
            **kwargs (P.kwargs): Keyword arguments passed to the callable.

        Returns:
            R: Value returned by the wrapped callable.
        """
        self.calls += 1
        print(f"Call {self.calls} of {self.function.__name__!r}")
        return self.function(*args, **kwargs)


def debug[**P, R](function: Callable[P, R], /) -> Callable[P, R]:
    """Print a function call and its return value.

    The decorator preserves the wrapped function's parameters and
    return type.

    Args:
        function (Callable[P, R]): Function to decorate.

    Returns:
        Callable[P, R]: Decorated function.

    Example::

        @debug
        def say_hi(name: str) -> str:
            return f"Hi {name}!"


        say_hi("ProtoTools")

    Output::

        Calling: say_hi('ProtoTools')
        'say_hi' returned 'Hi ProtoTools!'
    """

    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        args_repr = [repr(argument) for argument in args]
        kwargs_repr = [f"{key}={value!r}" for key, value in kwargs.items()]
        signature = ", ".join(args_repr + kwargs_repr)
        print(f"Calling: {function.__name__}({signature})")
        value = function(*args, **kwargs)
        print(f"{function.__name__!r} returned {value!r}")
        return value

    return wrapper


def obsolete(message: str) -> AnyDecorator:
    """Mark a function as obsolete and emit a deprecation warning.

    A :class:`DeprecationWarning` is emitted every time the decorated
    function is called.

    Args:
        message (str): Explanation of the deprecation and, optionally,
            the recommended replacement.

    Returns:
        Decorator[P, R]: Decorator for the target function.

    Example::

        @obsolete("use 'g()' instead")
        def f() -> str:
            return "version 1.0"
    """

    def decorator[**P, R](function: Callable[P, R]) -> Callable[P, R]:
        warning_message = f"{function.__qualname__} is obsolete: {message}"

        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            warnings.warn(warning_message, DeprecationWarning, stacklevel=2)
            return function(*args, **kwargs)

        return wrapper

    return decorator


def register(function: FuncType, /) -> FuncType:
    """Register a callable as a plugin.

    The callable is stored in :data:`PLUGINS` using its ``__name__`` as
    the plugin key.

    Args:
        function (FuncType): Callable to register.

    Returns:
        FuncType: The original callable unchanged.

    Example::

        @register
        def greet() -> str:
            return "Hello"


        print(PLUGINS["greet"]())
    """
    PLUGINS[function.__name__] = function
    return function


@overload
def slow_down[**P, R](function: Callable[P, R], /) -> Callable[P, R]: ...


@overload
def slow_down(function: None = None, *, seconds: float = 1.0) -> AnyDecorator: ...


def slow_down[**P, R](
    function: Callable[P, R] | None = None, *, seconds: float = 1.0
) -> Callable[P, R] | AnyDecorator:
    """Delay execution of a function by a fixed amount of time.

    Supports both ``@slow_down`` and ``@slow_down(seconds=...)`` syntax.

    Args:
        function (Callable[P, R] | None): Function being decorated.
            Defaults to ``None``.
        seconds (float): Number of seconds to wait before execution.
            Defaults to ``1.0``.

    Returns:
        Callable[P, R] | Decorator[P, R]: Decorated function or a
        decorator, depending on usage.

    Raises:
        ValueError: If ``seconds`` is negative.

    Example::

        @slow_down(seconds=2)
        def process() -> None:
            print("Done")
    """
    if seconds < 0:
        raise ValueError("seconds must be greater than or equal to zero")

    def decorator[**FP, FR](target: Callable[FP, FR]) -> Callable[FP, FR]:
        @wraps(target)
        def wrapper(*args: FP.args, **kwargs: FP.kwargs) -> FR:
            time.sleep(seconds)
            return target(*args, **kwargs)

        return wrapper

    if function is None:
        return decorator
    return decorator(function)


@overload
def timer[**P, R](function: Callable[P, R], /) -> Callable[P, R]: ...


@overload
def timer(
    function: None = None, *, fg: str | None = None, bg: str | None = None
) -> AnyDecorator: ...


def timer[**P, R](
    function: Callable[P, R] | None = None,
    *,
    fg: str | None = None,
    bg: str | None = None,
) -> Callable[P, R] | AnyDecorator:
    """Print the execution time of a function.

    Supports both ``@timer`` and ``@timer(...)`` syntax.

    Args:
        function (Callable[P, R] | None): Function being decorated.
            Defaults to ``None``.
        fg (str | None): Foreground color. Defaults to ``None``.
        bg (str | None): Background color. Defaults to ``None``.

    Returns:
        Callable[P, R] | Decorator[P, R]: Decorated function or
        decorator.

    Example::

        @timer(fg="green")
        def calculate() -> int:
            return sum(range(10_000))
    """
    colorize = create_color(fg=fg if fg is not None else "white", bg=bg)

    def decorator(target: Callable[P, R]) -> Callable[P, R]:
        @wraps(target)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start_time = time.perf_counter()
            value = target(*args, **kwargs)
            elapsed = time.perf_counter() - start_time
            print(colorize(f"Finished {target.__name__!r} in {elapsed:.6f} secs"))
            return value

        return wrapper

    if function is None:
        return decorator
    return decorator(function)


@overload
def repeat[**P, R](function: Callable[P, R], /) -> Callable[P, R]: ...


@overload
def repeat(function: None = None, *, n: int = 2) -> AnyDecorator: ...


def repeat[**P, R](
    function: Callable[P, R] | None = None, *, n: int = 2
) -> Callable[P, R] | AnyDecorator:
    """Repeat a function a fixed number of times.

    The return value from the final invocation is returned.

    Supports both ``@repeat`` and ``@repeat(n=...)`` syntax.

    Args:
        function (Callable[P, R] | None): Function being decorated.
            Defaults to ``None``.
        n (int): Number of times to invoke the function.
            Defaults to ``2``.

    Returns:
        Callable[P, R] | Decorator[P, R]: Decorated function or
        decorator.

    Raises:
        ValueError: If ``n`` is less than one.

    Example::

        @repeat(n=4)
        def say_hi(name: str) -> None:
            print(f"Hi {name}!")
    """
    if n < 1:
        raise ValueError("n must be greater than or equal to one")

    def decorator[**FP, FR](target: Callable[FP, FR]) -> Callable[FP, FR]:
        @wraps(target)
        def wrapper(*args: FP.args, **kwargs: FP.kwargs) -> FR:
            value = target(*args, **kwargs)
            for _ in range(1, n):
                value = target(*args, **kwargs)
            return value

        return wrapper

    if function is None:
        return decorator
    return decorator(function)


def singleton[T](cls: type[T]) -> type[T]:
    """Turn a class into a singleton.

    Only one instance of the decorated class is created. Subsequent
    construction calls return the same instance without invoking the
    class constructor again.

    Args:
        cls (type[T]): Class to decorate.

    Returns:
        type[T]: Singleton class interface.

    Example::

        @singleton
        class Settings:
            def __init__(self) -> None:
                self.value = 42


        first = Settings()
        second = Settings()
        assert first is second
    """

    class SingletonMeta(type(cls)):
        _instance: T | None = None

        def __call__(self, *args: Any, **kwargs: Any) -> T:
            if self._instance is None:
                self._instance = cast(T, super().__call__(*args, **kwargs))
            return self._instance

    class Singleton(cls, metaclass=SingletonMeta):
        pass

    Singleton.__name__ = cls.__name__
    Singleton.__qualname__ = cls.__qualname__
    Singleton.__module__ = cls.__module__
    Singleton.__doc__ = cls.__doc__
    Singleton.__annotations__ = getattr(cls, "__annotations__", {}).copy()
    return cast(type[T], Singleton)


def banner(title: str, width: int = 80, style: str = "double") -> AnyDecorator:
    """Print a decorative banner around function execution.

    The title and top border are printed before the decorated function
    executes. The bottom border is printed after execution completes.

    Args:
        title (str): Banner title.
        width (int): Width of the banner. Defaults to ``80``.
        style (str): Border style. Defaults to ``"double"``.

    Returns:
        Decorator[P, R]: Decorator for the target function.

    Raises:
        ValueError: If ``width`` is less than one.

    Example::

        @banner("ProtoTools", width=40)
        def message() -> None:
            print("Hello!")


        message()
    """
    if width < 1:
        raise ValueError("width must be greater than zero")
    border = Border(style)

    def decorator[**P, R](function: Callable[P, R]) -> Callable[P, R]:
        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            print(border.horizontal * width)
            print(title.center(width))
            value = function(*args, **kwargs)
            print(border.horizontal * width)
            return value

        return wrapper

    return decorator


def inject(
    injected: Callable[..., Any],
    *,
    values: Sequence[Any] | None = None,
    after: bool = True,
) -> AnyDecorator:
    """Inject a callable before or after another function.

    Args:
        injected (Callable[..., Any]): Callable to execute.
        values (Sequence[Any] | None): Positional arguments passed to
            ``injected``. Defaults to ``None``.
        after (bool): If ``True``, execute ``injected`` after the target
            function. If ``False``, execute it before. Defaults to
            ``True``.

    Returns:
        Decorator[P, R]: Decorator for the target function.

    Example::

        def notify(message: str) -> None:
            print(message)


        @inject(notify, values=("Starting",), after=False)
        @inject(notify, values=("Ending",))
        def process(value: int) -> None:
            print(value ** 2)
    """
    arguments = () if values is None else tuple(values)

    def decorator[**P, R](function: Callable[P, R]) -> Callable[P, R]:
        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            if not after:
                injected(*arguments)
            value = function(*args, **kwargs)
            if after:
                injected(*arguments)
            return value

        return wrapper

    return decorator


@overload
def retry[**P, R](function: Callable[P, R], /) -> Callable[P, R]: ...


@overload
def retry(
    function: None = None,
    *,
    tries: int = 3,
    default: None = None,
    exceptions: type[BaseException] | tuple[type[BaseException], ...] = RetryableError,
) -> AnyDecorator: ...


@overload
def retry[D](
    function: None = None,
    *,
    tries: int = 3,
    default: Any,
    exceptions: type[BaseException] | tuple[type[BaseException], ...] = RetryableError,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]: ...


def retry[**P, R](
    function: Callable[P, R] | None = None,
    *,
    tries: int = 3,
    default: Any = None,
    exceptions: type[BaseException] | tuple[type[BaseException], ...] = RetryableError,
) -> Callable[P, R] | AnyDecorator:
    """Retry a function when selected exceptions are raised.

    Each function invocation gets its own retry counter.

    By default, only :class:`RetryableError` triggers a retry. This
    prevents unrelated exceptions from being silently retried.

    Args:
        function (Callable[P, R] | None): Function being decorated.
            Defaults to ``None``.
        tries (int): Maximum number of attempts.
            Defaults to ``3``.
        default (R | None): Value returned when all attempts fail.
            Defaults to ``None``.
        exceptions (type[BaseException] | tuple[type[BaseException], ...]):
            Exception type or types that trigger a retry.
            Defaults to :class:`RetryableError`.

    Returns:
        Callable[P, R] | Decorator[P, R]: Decorated function or
        decorator.

    Raises:
        ValueError: If ``tries`` is less than one.

    Example::

        @retry(tries=3, default=0)
        def get_number() -> int:
            raise RetryableError("Temporary failure")
    """
    if tries < 1:
        raise ValueError("tries must be greater than or equal to one")

    def decorator[**FP, FR](target: Callable[FP, FR]) -> Callable[FP, FR | Any]:
        @wraps(target)
        def wrapper(*args: FP.args, **kwargs: FP.kwargs) -> FR | Any:
            last_error: BaseException | None = None
            for attempt in range(1, tries + 1):
                try:
                    return target(*args, **kwargs)
                except exceptions as error:
                    last_error = error
                    print(f"Retrying ({attempt}): {error}")
            if default is not None:
                return default
            if last_error is not None:
                raise last_error
            raise RuntimeError("retry completed without a successful result")

        return wrapper

    if function is None:
        return decorator
    return decorator(function)


@overload
def handle_error[**P, R](function: Callable[P, R], /) -> Callable[P, R | None]: ...


@overload
def handle_error(
    function: None = None,
    *,
    message: str = "Error:",
    exceptions: type[Exception] | tuple[type[Exception], ...] = Exception,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]: ...


def handle_error[**P, R](
    function: Callable[P, R] | None = None,
    *,
    message: str = "Error:",
    exceptions: type[Exception] | tuple[type[Exception], ...] = Exception,
) -> Callable[P, R | None] | Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Handle selected exceptions raised by a decorated function.

    Matching exceptions are caught, formatted and printed. When an
    exception is handled, the decorated function returns ``None``.

    Args:
        function (Callable[P, R] | None): Function being decorated.
            Defaults to ``None``.
        message (str): Prefix printed before the exception.
            Defaults to ``"Error:"``.
        exceptions (type[Exception] | tuple[type[Exception], ...]):
            Exception type or types to handle.
            Defaults to :class:`Exception`.

    Returns:
        Callable: Decorated function or decorator, depending on usage.

    Example::

        @handle_error
        def parse(value: str) -> int:
            return int(value)


        result = parse("invalid")
    """

    def decorator[**FP, FR](target: Callable[FP, FR]) -> Callable[FP, FR | None]:
        @wraps(target)
        def wrapper(*args: FP.args, **kwargs: FP.kwargs) -> FR | None:
            try:
                return target(*args, **kwargs)
            except exceptions as error:
                print(f"{message} {error}")
                return None

        return wrapper

    if function is None:
        return decorator

    return decorator(function)
