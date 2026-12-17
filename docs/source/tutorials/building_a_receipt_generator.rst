
.. _building_a_receipt_generator:

Building an Receipt Generator
=============================

In this tutorial, you will build an interactive receipt generator using
``prototools``.

This example combines typed user inputs, structured data models with
``NamedTuple``, price calculations, decorated functions, and formatted tables to
create a command-line application that generates purchase receipts.

.. admonition:: What You Will Learn

   By the end of this tutorial, you will be able to:

   - Collect user selections using ``choice_input``.
   - Prompt for validated integer values with dynamic bounds using ``int_input``.
   - Model orders and totals cleanly using ``NamedTuple`` and type aliases.
   - Separate pricing calculations into reusable functions.
   - Generate formatted receipts using ``Table`` with conditional rows.
   - Decorate functions with ``banner`` to create structured terminal output.
   - Align console messages using ``text_align``.

Setup
-----

Create ``receipt.py`` and import the required modules:

.. code-block:: python

   from typing import Final, NamedTuple

   from prototools.components import Table
   from prototools.core import banner
   from prototools.inputs import choice_input, int_input

Define the pricing configuration, receipt width, and ``NamedTuple`` structures
for orders and calculated totals:

.. code-block:: python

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

Collecting Order Information
----------------------------

Define ``collect_order`` to gather and validate purchase details from the user.

Use ``choice_input`` for the product size and ``int_input`` for the quantity
and number of extra toppings. Setting ``max=quantity`` on ``extras`` ensures
the user does not request more toppings than ordered items:

.. code-block:: python

   def collect_order(config: PricingConfig) -> Order:
       size = choice_input(tuple(config["sizes"]))
       quantity = int_input("Quantity: ", min=1, max=100)
       extras = int_input("Additional toppings: ", min=0, max=quantity)
       return Order(size, quantity, extras)

Calculating the Order Total
---------------------------

Separate pricing logic from terminal formatting by returning a ``Totals``
instance from ``calculate``:

.. code-block:: python

   def calculate(order: Order, config: PricingConfig) -> Totals:
       base_cost = config["sizes"][order.size] * order.quantity
       extras_cost = config["charges"]["extra_topping"] * order.extras
       subtotal = base_cost + extras_cost
       tax = subtotal * config["charges"]["tax_rate"]
       return Totals(subtotal, tax, subtotal + tax)

Returning a ``NamedTuple`` makes field access explicit (``totals.subtotal``,
``totals.tax``, ``totals.total``) and easier to maintain.

Generating the Receipt
----------------------

Decorate ``generate`` with ``@banner("Receipt", width=RECEIPT_WIDTH)`` to frame
the output with a consistent header.

Build the table rows from the order and calculated totals. The toppings row is
included only when ``order.extras > 0``, switching between singular and plural
labels automatically:

.. code-block:: python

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

Using ``border="borderless"`` on ``Table`` keeps the receipt layout clean and
compact in the terminal.

Running the Application
-----------------------

Define ``main`` to coordinate order collection, receipt rendering, and the
centered closing message via ``text_align``:

.. code-block:: python

   def main() -> None:
       order = collect_order(PRICING_CONFIG)
       print(generate(order, PRICING_CONFIG))
       print(text_align("Thank you for your purchase!", RECEIPT_WIDTH))


   if name == "main":
       main()

Source Code
-----------

.. literalinclude:: ../../../examples/tutorials/receipt.py
   :caption: examples/tutorials/receipt_generator.py

Conclusion
----------

You have built an interactive receipt generator using ``prototools`` and typed
data structures:

- **Models:** ``Order`` and ``Totals`` clarify data passed between functions.
- **Inputs:** ``choice_input`` and ``int_input`` validate selections and bounds.
- **Calculations:** ``calculate`` computes item costs, subtotals, and taxes.
- **Decorators:** ``banner`` adds a structured header to the receipt.
- **Tables:** ``Table`` formats line items and summary rows cleanly.
- **Text Alignment:** ``text_align`` centers the closing message.

Next Steps
----------

Now that you have a working receipt generator, try extending it with a few
practical improvements:

- **Support multiple products**: Allow customers to add different items or sizes
  to a single ``Order``.
- **Customize discounts and taxes**: Apply promotional discounts before tax or
  adjust ``tax_rate`` per order.
- **Improve receipt formatting**: Include order timestamps, item IDs, or payment
  method details.
- **Support different currencies**: Format amounts with configurable currency
  symbols or locale rules.
