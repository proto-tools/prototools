import ast
import dataclasses
import inspect
import sys
import textwrap
from collections.abc import Callable, Iterable
from types import ModuleType
from typing import Any


def _validate_class(cls: type[Any]) -> None:
    """Ensure ``cls`` is a class type."""
    if not isinstance(cls, type):
        raise TypeError(f"Expected a class type, got {type(cls).__name__}.")


def _retrieve_local_name(value: object, *, depth: int) -> str:
    """Return the first local variable name referencing ``value``.

    The lookup starts from this helper's caller and traverses ``depth``
    additional caller frames. Values are compared using object identity
    rather than equality.

    Args:
        value (object): Object whose local variable name should be
            retrieved.
        depth (int): Number of additional caller frames to traverse.

    Returns:
        str: The first local variable name whose value is ``value``.

    Raises:
        RuntimeError: If the requested caller frame is unavailable.
        ValueError: If no local variable references ``value``.
    """
    frame = inspect.currentframe()
    try:
        if frame is None:
            raise RuntimeError("Cannot retrieve caller frame.")
        frame = frame.f_back
        for _ in range(depth):
            if frame is None:
                raise RuntimeError("Cannot retrieve caller frame.")
            frame = frame.f_back
        if frame is None:
            raise RuntimeError("Cannot retrieve caller frame.")
        for variable_name, variable_value in frame.f_locals.items():
            if variable_value is value:
                return variable_name
        raise ValueError("The provided value is not referenced by a local variable.")
    finally:
        del frame


def retrieve_argname(value: object) -> str:
    """Return the name of the caller's caller local variable referencing
    ``value``.

    The lookup is performed using object identity (``is``), not equality.
    When multiple local variables reference the same object, the first
    matching name is returned.

    Args:
        value (object): Object whose local variable name should be
            retrieved.

    Returns:
        str: The first local variable name that references ``value``.

    Raises:
        RuntimeError: If the caller's caller frame is unavailable.
        ValueError: If no local variable references ``value``.

    Examples:
        >>> def get_name(value: object) -> str:
        ...     return retrieve_argname(value)
        >>> value = object()
        >>> get_name(value)
        'value'
    """
    return _retrieve_local_name(value, depth=2)


def retrieve_varname(value: object) -> str:
    """Return the name of the caller's local variable referencing
    ``value``.

    The lookup is performed using object identity (``is``), not equality.
    When multiple local variables reference the same object, the first
    matching name is returned.

    Returns:
        str: The first local variable name that references ``value``.

    Raises:
        RuntimeError: If the caller frame cannot be inspected.
        ValueError: If no local variable references ``value``.

    Examples:
        >>> def get_name(value: object) -> str:
        ...     return retrieve_varname(value)
        >>> value = object()
        >>> get_name(value)
        'value'
    """
    return _retrieve_local_name(value, depth=1)


def return_names(name: str | None = None) -> list[str]:
    """Return the public names defined in an imported module.

    A public name is a module attribute whose name does not start with
    an underscore ``"_"``.

    Args:
        name (str | None): Name of the module registered in
            ``sys.modules``.

    Returns:
        list[str]: A list containing the module's public attribute
        names.

    Raises:
        ValueError: If ``name`` is ``None`` or an empty string.
        KeyError: If the module is not registered in ``sys.modules``.

    Examples:
        >>> names = return_names("math")
        >>> "sqrt" in names
        True
        >>> "__name__" in names
        False
    """
    if not name:
        raise ValueError("Argument 'name' is required.")
    module: ModuleType | None = sys.modules.get(name)
    if module is None:
        raise KeyError(f"Module '{name}' not found in sys.modules.")
    return [name for name in module.__dict__ if not name.startswith("_")]


def _init_self_attributes(cls: type[Any]) -> list[str]:
    init_method = cls.__dict__.get("__init__")
    if not callable(init_method):
        return []
    try:
        source = inspect.getsource(init_method)
    except (OSError, TypeError):
        return []
    tree = ast.parse(textwrap.dedent(source))
    names: list[str] = []
    seen: set[str] = set()
    for node in ast.walk(tree):
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            targets.extend(node.targets)
        elif isinstance(node, ast.AnnAssign):
            targets.append(node.target)
        for target in targets:
            if (
                isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id == "self"
                and not target.attr.startswith("_")
                and target.attr not in seen
            ):
                seen.add(target.attr)
                names.append(target.attr)
    return names


def retrieve_attributes(cls: type[Any]) -> list[str]:
    """Return public attribute names defined on a class.

    For dataclasses, field names are returned in declaration order. For
    regular classes, public annotated names and non-callable class
    attributes are collected without duplicates.

    Args:
        cls (type[Any]): Target class to inspect.

    Returns:
        list[str]: Public attribute names of ``cls``.

    Raises:
        TypeError: If ``cls`` is not a class.
    """
    _validate_class(cls)
    if dataclasses.is_dataclass(cls):
        return [field.name for field in dataclasses.fields(cls)]
    names: list[str] = []
    seen: set[str] = set()
    annotations = getattr(cls, "__annotations__", {})
    for attr_name in annotations:
        if not attr_name.startswith("_") and attr_name not in seen:
            seen.add(attr_name)
            names.append(attr_name)
    for attr_name, raw_value in cls.__dict__.items():
        if attr_name.startswith("_") or attr_name in seen:
            continue
        if isinstance(raw_value, (classmethod, staticmethod, property)) or callable(
            raw_value
        ):
            continue
        seen.add(attr_name)
        names.append(attr_name)
    for attr_name in _init_self_attributes(cls):
        if attr_name not in seen:
            seen.add(attr_name)
            names.append(attr_name)
    return names


def retrieve_methods(cls: type[Any]) -> list[str]:
    """Return public method names defined directly on a class.

    Excludes private/dunder names starting with ``"_"`` and methods
    inherited from base classes such as ``object``.

    Args:
        cls (type[Any]): Target class to inspect.

    Returns:
        list[str]: Public method names defined on ``cls``.

    Raises:
        TypeError: If ``cls`` is not a class.
    """
    _validate_class(cls)
    methods: list[str] = []
    for name, member in cls.__dict__.items():
        if name.startswith("_"):
            continue
        if inspect.isfunction(member) or isinstance(
            member, (classmethod, staticmethod)
        ):
            methods.append(name)
    return methods


def compose(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Compose unary functions from left to right.

    The returned callable passes its argument through each function in
    the order provided. For example, ``compose(f, g, h)(value)`` is
    equivalent to ``h(g(f(value)))``.

    Args:
        *functions (Callable[[Any], Any]): Unary callables to compose.
            Functions are applied in the order provided.

    Returns:
        Callable[[Any], Any]: A callable representing the composition of
        ``functions``.

    Raises:
        ValueError: If no functions are provided.
        TypeError: If any argument is not callable.

    Examples:
        >>> def double(value: int) -> int:
        ...     return value * 2
        >>> def increment(value: int) -> int:
        ...     return value + 1
        >>> transform = compose(double, increment)
        >>> transform(3)
        7

        >>> transform = compose(
        ...     lambda value: value + 1,
        ...     lambda value: value * 2,
        ... )
        >>> transform(3)
        8

        Different input and output types are supported:

        >>> transform = compose(str, len)
        >>> transform(12345)
        5
    """
    if not functions:
        raise ValueError("At least one function is required.")
    if not all(callable(function) for function in functions):
        raise TypeError("All arguments must be callable.")

    def composed(value: Any) -> Any:
        for function in functions:
            value = function(value)
        return value

    return composed


def _normalize_arguments(args: str | Iterable[str]) -> list[str]:
    """Normalize function arguments into individual declarations.

    String arguments may use comma-separated or whitespace-separated
    notation. Empty declarations are preserved for comma-separated input
    so that malformed function signatures are rejected by Python's parser.

    Args:
        args (str | Iterable[str]): Function argument declarations.

    Returns:
        list[str]: A list of normalized argument declarations.
    """
    if isinstance(args, str):
        args = args.strip()
        if not args:
            return []
        if "," in args:
            return [arg.strip() for arg in args.split(",")]
        return [arg for arg in args.split() if arg]
    return [arg for arg in (str(arg).strip() for arg in args) if arg]


def _build_function_source(name: str, args: list[str], body: str) -> str:
    """Build valid Python source code for a dynamically created function."""
    formatted_args = ", ".join(args)
    normalized_body = textwrap.dedent(body).strip() or "pass"
    indented_body = textwrap.indent(normalized_body, "    ")
    return f"def {name}({formatted_args}):\n{indented_body}\n"


def create_function(
    name: str,
    args: str | Iterable[str],
    body: str,
    *,
    globals_dict: dict[str, Any] | None = None,
) -> Callable[..., Any]:
    """Create a function dynamically from its name, arguments, and body.

    The function source is assembled and compiled using :func:`exec`.
    Arguments can be provided either as a comma-separated string or as
    an iterable of argument declarations.

    Args:
        name (str): Name of the generated function.
        args (str | Iterable[str]): Function parameters, such as
            ``"x, y=1"`` or ``["x", "y=1"]``.
        body (str): Python statements forming the function body.
        globals_dict (dict[str, Any] | None, optional): Optional namespace
            made available to the generated function.

    Returns:
        Callable[..., Any]: The dynamically created function.

    Raises:
        SyntaxError: If the generated function cannot be compiled.
        KeyError: If the generated function is not present in the
            execution namespace after compilation.

    Example:

        >>> add = create_function("add", "x, y=1", "return x + y")
        >>> add(2)
        3
        >>> add(2, 3)
        5

        >>> multiply = create_function(
        ...     "multiply",
        ...     ["x", "y"],
        ...     "return x * y",
        ... )
        >>> multiply(3, 4)
        12
    """
    parameters = _normalize_arguments(args)
    source = _build_function_source(name, parameters, body)
    namespace: dict[str, Any] = {}
    if globals_dict is not None:
        namespace.update(globals_dict)
    try:
        exec(source, namespace)  # noqa: S102
    except SyntaxError as error:
        raise SyntaxError(
            f"Failed to compile dynamic function '{name}': {error}"
        ) from error
    return namespace[name]
