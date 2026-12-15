import math
from dataclasses import dataclass

import pytest

from prototools.utils.functions import (
    compose,
    create_function,
    retrieve_argname,
    retrieve_attributes,
    retrieve_methods,
    retrieve_varname,
    return_names,
)


def test_retrieve_argname() -> None:
    def helper(value: object) -> str:
        return retrieve_argname(value)

    my_variable = object()
    assert helper(my_variable) == "my_variable"


def test_retrieve_argname_uses_identity() -> None:
    class EqualObject:
        def __eq__(self, other: object) -> bool:
            return True

    value = EqualObject()
    other_value = EqualObject()

    def helper(item: object) -> str:
        return retrieve_argname(item)

    assert value == other_value
    assert value is not other_value
    assert helper(value) == "value"


def test_retrieve_argname_raises_when_value_is_not_referenced() -> None:
    def helper(value: object) -> str:
        return retrieve_argname(value)

    _ = object()
    with pytest.raises(ValueError, match="not referenced by a local variable"):
        helper(object())


def test_retrieve_varname() -> None:
    local_name = object()
    assert retrieve_varname(local_name) == "local_name"


def test_retrieve_varname_uses_identity() -> None:
    class EqualObject:
        def __eq__(self, other: object) -> bool:
            return True

    value = EqualObject()
    other_value = EqualObject()
    assert value == other_value
    assert value is not other_value
    assert retrieve_varname(value) == "value"


def test_retrieve_varname_raises_when_value_is_not_referenced() -> None:
    with pytest.raises(ValueError, match="not referenced by a local variable"):
        retrieve_varname(object())


def test_return_names_with_module() -> None:
    names = return_names("math")
    assert "sqrt" in names
    assert "__name__" not in names


def test_return_names_excludes_private_names() -> None:
    names = return_names("math")
    assert all(not name.startswith("_") for name in names)


def test_return_names_requires_name() -> None:
    with pytest.raises(ValueError, match="Argument 'name' is required"):
        return_names(None)


def test_return_names_rejects_empty_name() -> None:
    with pytest.raises(ValueError, match="Argument 'name' is required"):
        return_names("")


def test_return_names_missing_module() -> None:
    with pytest.raises(KeyError, match="not found in sys.modules"):
        return_names("non_existent_module_xyz")


def test_compose_applies_functions_from_left_to_right() -> None:
    def increment(value: int) -> int:
        return value + 1

    def double(value: int) -> int:
        return value * 2

    transform = compose(increment, double)
    assert transform(3) == 8


def test_compose_supports_multiple_functions() -> None:
    transform = compose(lambda x: x + 1, lambda x: x * 2, lambda x: x - 3)
    assert transform(5) == 9


def test_compose_supports_single_function() -> None:
    transform = compose(lambda value: value * 2)
    assert transform(4) == 8


def test_compose_can_transform_value_type() -> None:
    transform = compose(str, len)
    assert transform(12345) == 5


def test_compose_preserves_function_result() -> None:
    result = object()
    transform = compose(lambda _: result)
    assert transform("input") is result


def test_compose_propagates_exceptions() -> None:
    def fail(_: object) -> None:
        raise RuntimeError("something went wrong")

    transform = compose(fail)
    with pytest.raises(RuntimeError, match="something went wrong"):
        transform("value")


def test_compose_requires_at_least_one_function() -> None:
    with pytest.raises(ValueError, match="At least one function"):
        compose()


def test_compose_requires_callables() -> None:
    with pytest.raises(TypeError, match="callable"):
        compose(lambda value: value, "not callable")  # type: ignore[arg-type]


def test_compose_does_not_execute_functions_until_called() -> None:
    calls: list[str] = []

    def first(value: int) -> int:
        calls.append("first")
        return value + 1

    def second(value: int) -> int:
        calls.append("second")
        return value * 2

    transform = compose(first, second)
    assert calls == []
    assert transform(3) == 8
    assert calls == ["first", "second"]


def test_create_function_with_whitespace_separated_args() -> None:
    function = create_function("compute", "x y i", "return (x + y) * i")
    assert function(2, 3, 4) == 20


def test_create_function_with_comma_separated_args() -> None:
    function = create_function("compute", "x, y, i", "return (x + y) * i")
    assert function(2, 3, 4) == 20


def test_create_function_with_iterable_args() -> None:
    function = create_function("add", ["a", "b"], "return a + b")
    assert function(5, 10) == 15


def test_create_function_supports_default_args() -> None:
    function = create_function("add", "x, y=1", "return x + y")
    assert function(2) == 3
    assert function(2, 3) == 5


def test_create_function_supports_keyword_args() -> None:
    function = create_function("subtract", "x, y", "return x - y")
    assert function(x=5, y=2) == 3


def test_create_function_with_globals() -> None:
    def helper(value: int) -> int:
        return value * 10

    function = create_function(
        "call_helper", "x", "return helper(x)", globals_dict={"helper": helper}
    )
    assert function(3) == 30


def test_create_function_supports_standard_library_globals() -> None:
    function = create_function(
        "calculate", "x", "return sqrt(x)", globals_dict={"sqrt": math.sqrt}
    )
    assert function(9) == 3


def test_create_function_supports_multiline_body() -> None:
    function = create_function(
        "calculate",
        "x",
        """
        result = x * 2
        return result + 1
        """,
    )
    assert function(4) == 9


def test_create_function_with_empty_body() -> None:
    function = create_function("noop", "x", "")
    assert function(42) is None


def test_create_function_preserves_name() -> None:
    function = create_function("custom_name", "x", "return x")
    assert function.__name__ == "custom_name"


def test_create_function_invalid_syntax_raises_syntax_error() -> None:
    with pytest.raises(SyntaxError, match="Failed to compile dynamic function"):
        create_function("broken", "x", "return x +")


def test_create_function_invalid_args_raise_syntax_error() -> None:
    with pytest.raises(SyntaxError, match="Failed to compile dynamic function"):
        create_function("broken", "x=,", "return x")


@pytest.mark.parametrize("not_a_class", [123, "Person", lambda x: x, object()])
def test_retrieve_attributes_requires_class(not_a_class: object) -> None:
    with pytest.raises(TypeError, match="Expected a class type"):
        retrieve_attributes(not_a_class)  # type: ignore[arg-type]


def test_retrieve_attributes_from_dataclass() -> None:
    @dataclass
    class SampleData:
        name: str
        count: int
        _hidden: str = "secret"

    assert retrieve_attributes(SampleData) == ["name", "count", "_hidden"]


def test_retrieve_attributes_from_regular_class_and_init() -> None:
    class SampleClass:
        class_attr = "shared"
        _private_class_attr = "ignored"
        annotated_only: float

        def __init__(self, first: str, second: int) -> None:
            self.first = first
            self.second = second
            self._internal = "skip"

        def method(self) -> None:
            pass

        @classmethod
        def cls_method(cls) -> None:
            pass

        @staticmethod
        def st_method() -> None:
            pass

        @property
        def prop(self) -> int:
            return 1

    assert retrieve_attributes(SampleClass) == [
        "annotated_only",
        "class_attr",
        "first",
        "second",
    ]


def test_retrieve_attributes_deduplicates_order() -> None:
    class DuplicatedAttrs:
        value: int

        def __init__(self, value: int) -> None:
            self.value = value
            self.extra = 1
            self.extra = 2

    assert retrieve_attributes(DuplicatedAttrs) == ["value", "extra"]


@pytest.mark.parametrize("not_a_class", [123, "Person", lambda x: x, object()])
def test_retrieve_methods_requires_class(not_a_class: object) -> None:
    with pytest.raises(TypeError, match="Expected a class type"):
        retrieve_methods(not_a_class)  # type: ignore[arg-type]


def test_retrieve_methods_returns_direct_public_methods_only() -> None:
    class Base:
        def inherited(self) -> None:
            pass

    class Child(Base):
        class_var = 10

        def __init__(self) -> None:
            pass

        def _private(self) -> None:
            pass

        def __dunder__(self) -> None:
            pass

        def alpha(self) -> None:
            pass

        @classmethod
        def create(cls) -> "Child":
            return cls()

        @staticmethod
        def util() -> str:
            return "ok"

        @property
        def computed(self) -> int:
            return 0

    assert retrieve_methods(Child) == ["alpha", "create", "util"]
