from typing import Final, NamedTuple

from prototools.components import Table
from prototools.core import banner
from prototools.inputs import choice_input, int_input
from prototools.utils import text_align

type PricingConfig = dict[str, dict[str, float]]

PRICING_CONFIG: Final[PricingConfig] = {
    "sizes": {"small": 6.5, "medium": 12.35, "family": 22.5},
    "charges": {"extra_topping": 1.5, "tax_rate": 0.12},
}
RECEIPT_WIDTH: Final[int] = 60


class Order(NamedTuple):
    size: str
    quantity: int
    extras: int


class Totals(NamedTuple):
    subtotal: float
    tax: float
    total: float


def collect_order(config: PricingConfig) -> Order:
    size = choice_input(tuple(config["sizes"]))
    quantity = int_input("Quantity: ", min=1, max=100)
    extras = int_input("Additional toppings: ", min=0, max=quantity)
    return Order(size, quantity, extras)


def calculate(order: Order, config: PricingConfig) -> Totals:
    base_cost = config["sizes"][order.size] * order.quantity
    extras_cost = config["charges"]["extra_topping"] * order.extras
    subtotal = base_cost + extras_cost
    tax = subtotal * config["charges"]["tax_rate"]
    return Totals(subtotal, tax, subtotal + tax)


@banner("Receipt", width=RECEIPT_WIDTH)
def generate(order: Order, config: PricingConfig) -> str:
    totals = calculate(order, config)
    unit_price = config["sizes"][order.size]
    extra_price = config["charges"]["extra_topping"]
    tax_rate = config["charges"]["tax_rate"]
    rows = [
        [
            f"{order.quantity} x {order.size.capitalize()}",
            f"$ {unit_price:.2f} each",
            f"$ {unit_price * order.quantity:.2f}",
        ],
    ]
    if order.extras > 0:
        label = "topping" if order.extras == 1 else "toppings"
        rows.append(
            [
                f"{order.extras} Extra {label}",
                f"$ {extra_price:.2f} each",
                f"$ {order.extras * extra_price:.2f}",
            ]
        )
    rows.extend(
        [
            ["", "", ""],
            ["", "Subtotal", f"$ {totals.subtotal:.2f}"],
            ["", f"Tax ({tax_rate:.0%})", f"$ {totals.tax:.2f}"],
            ["", "Total", f"$ {totals.total:.2f}"],
        ]
    )
    return Table(rows, border="borderless").to_str()


def main() -> None:
    order = collect_order(PRICING_CONFIG)
    print(generate(order, PRICING_CONFIG))
    print(text_align("Thank you for your purchase!", RECEIPT_WIDTH))


if __name__ == "__main__":
    main()
