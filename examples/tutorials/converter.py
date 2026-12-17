from collections.abc import Callable

from prototools.inputs import float_input
from prototools.menu import Menu


def get_user_input(message: str, function: Callable[[float], float | None]) -> None:
    print(function(float_input(message)))


def fahrenheit_to_celsius(value: float) -> float:
    return (value - 32) * (5 / 9)


def celsius_to_fahrenheit(value: float) -> float:
    return (value * 9 / 5) + 32


def main() -> None:
    menu = Menu(
        title="Temperature Converter",
        prologue="Select a conversion option below:",
        color="yellow",
        color_select="red",
        border="double",
        epilogue="Use arrow keys to navigate and Enter to select.",
        footer="Powered by ProtoTools",
        items=(
            (
                "Fahrenheit to Celsius",
                lambda: get_user_input("Temperature (°F): ", fahrenheit_to_celsius),
            ),
            (
                "Celsius to Fahrenheit",
                lambda: get_user_input("Temperature (°C): ", celsius_to_fahrenheit),
            ),
            (
                "°C to °F (custom prompt)",
                lambda: get_user_input("> ", lambda x: celsius_to_fahrenheit(x)),
            ),
            (
                "°C to °F (quick test with 2.0 °C)",
                lambda x: celsius_to_fahrenheit(x),
                (2.0,),
            ),
        ),
    )
    menu.run()


if __name__ == "__main__":
    main()
