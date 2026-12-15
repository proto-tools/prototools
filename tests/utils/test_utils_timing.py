from unittest.mock import MagicMock, patch

from prototools.utils.timing import (
    _,
    time_functions,
    time_functions_custom,
    time_functions_globals,
)


def sample_func(x: int) -> int:
    return x * 2


def test_translation() -> None:
    assert _("took", "en") == "took"
    assert _("took", "es") == "tardó"
    assert _("unknown_key", "es") == "unknown_key"
    assert _("took", "fr") == "took"


@patch("builtins.print")
def test_time_functions_list(mock_print: MagicMock) -> None:
    time_functions([sample_func], args=(5,), number=10, lang="en")
    mock_print.assert_called_once()
    assert "'sample_func' took" in mock_print.call_args[0][0]


@patch("builtins.print")
def test_time_functions_dict_spanish(mock_print: MagicMock) -> None:
    funcs = {"double": sample_func}
    time_functions(funcs, args=(3,), kwargs={}, number=5, lang="es")
    mock_print.assert_called_once()
    assert "'double' tardó" in mock_print.call_args[0][0]


@patch("builtins.print")
def test_time_functions_globals(mock_print: MagicMock) -> None:
    global_ns = {"sample_func": sample_func}
    time_functions_globals(
        [sample_func],
        args=(4,),
        globals=global_ns,
        number=5,
        lang="en",
    )
    mock_print.assert_called_once()
    assert "'sample_func' took" in mock_print.call_args[0][0]


@patch("builtins.print")
def test_time_functions_custom(mock_print: MagicMock) -> None:
    global_ns = {"sample_func": sample_func}
    time_functions_custom(
        {"sample_func": sample_func},
        args=(10,),
        globals=global_ns,
        number=5,
        lang="en",
    )
    mock_print.assert_called_once()
    assert "'sample_func' took" in mock_print.call_args[0][0]
