from collections.abc import Callable

from prototools.inputs import float_input
from prototools.menu import Menu
from prototools.utils import create_function, textbox


def get_user_input(operation: Callable[[float, float], float | str]) -> None:
    x, y = float_input("First number: "), float_input("Second number: ")
    print(textbox(f"Result: {operation(x, y)}"))


def division(x: float, y: float) -> float | str:
    try:
        return x / y
    except ZeroDivisionError:
        return "Can't divide by zero"


def main() -> None:
    add, sub, mul = [
        create_function(fn, ("x", "y"), f"return x {operator} y")
        for fn, operator in (("add", "+"), ("sub", "-"), ("mul", "*"))
    ]
    menu = Menu()
    menu.add_items(
        (
            ("Addition", lambda: get_user_input(add)),
            ("Subtraction", lambda: get_user_input(sub)),
            ("Multiplication", lambda: get_user_input(mul)),
            ("Division", lambda: get_user_input(division)),
            ("About", lambda: print(textbox("Just Another Simple Calculator"))),
        )
    )
    menu.run()


if __name__ == "__main__":
    main()
