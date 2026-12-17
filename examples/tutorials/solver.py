from cmath import sqrt

from prototools.inputs import int_input
from prototools.menu import Menu


def main():
    roots = lambda a, b, c: tuple(
        (-b + s * sqrt(b**2 - 4 * a * c)) / (2 * a) for s in (1, -1)
    )
    triangle_area, sqrt_sum = lambda b, h: b * h / 2, lambda x, y: sqrt(x + y)
    run = lambda fn, *prompts: lambda: print(fn(*(int_input(p) for p in prompts)))
    menu = Menu()
    menu.add_items(
        (
            (
                "Square root of the sum of two numbers",
                run(sqrt_sum, "First number: ", "Second number: "),
            ),
            (
                "Quadratic equation solver",
                run(roots, "Coefficient a: ", "Coefficient b: ", "Coefficient c: "),
            ),
            (
                "Area of Triangle",
                run(triangle_area, "Base: ", "Height: "),
            ),
        )
    )
    menu.run()


if __name__ == "__main__":
    main()
