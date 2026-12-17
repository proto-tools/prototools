.. _building_an_interactive_calculator:

Building an Interactive Calculator
==================================

In this tutorial, you will build an interactive command-line calculator using
``prototools``.

This example combines interactive menus, typed numeric input, dynamically
generated functions, and formatted terminal output into a compact console
application.

.. admonition:: What You Will Learn

   By the end of this tutorial, you will be able to:

   - Build interactive menus with ``Menu``.
   - Prompt for and validate floating-point numbers using ``float_input``.
   - Create operation functions dynamically with ``create_function``.
   - Format console output inside a border with ``textbox``.
   - Handle edge cases such as division by zero cleanly.

Setup
-----

Create ``calculator.py`` and import the required modules:

.. code-block:: python

   from collections.abc import Callable

   from prototools.inputs import float_input
   from prototools.menu import Menu
   from prototools.utils import create_function, textbox

Collecting User Input
---------------------

Define ``get_user_input`` that reads two floating-point values via ``float_input``,
runs the selected operation, and prints the result framed with ``textbox``:

.. code-block:: python

   def get_user_input(operation: Callable[[float, float], float | str]) -> None:
       x, y = float_input("First number: "), float_input("Second number: ")
       print(textbox(f"Result: {operation(x, y)}"))

Defining Calculator Operations
------------------------------

Define ``division`` explicitly so ``ZeroDivisionError`` returns a clear message
instead of raising an unhandled exception:

.. code-block:: python

   def division(x: float, y: float) -> float | str:
       try:
           return x / y
       except ZeroDivisionError:
           return "Can't divide by zero"

Use ``create_function`` to generate the remaining arithmetic operations at
runtime:

.. code-block:: python
   :emphasize-lines: 3-4

   def main() -> None:
       add, sub, mul = [
           create_function(fn, ("x", "y"), f"return x {operator} y")
           for fn, operator in (("add", "+"), ("sub", "-"), ("mul", "*"))
       ]

Building the Interactive Menu
-----------------------------

Create a ``Menu`` instance, register each action with ``add_items``, and start
the loop with ``menu.run()``. Wrapping calls in ``lambda`` defers execution
until the user selects an option:

.. code-block:: python
   :emphasize-lines: 6-16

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

Source Code
-----------

.. literalinclude:: ../../../examples/tutorials/calculator.py
   :caption: examples/tutorials/calculator.py

Conclusion
----------

You have built an interactive CLI calculator using core features of
``prototools``:

- **Inputs:** ``float_input`` prompts for and converts floating-point values.
- **Menus:** ``Menu`` manages interactive selection and execution flow.
- **Dynamic Functions:** ``create_function`` builds callables at runtime.
- **Formatting:** ``textbox`` draws a bordered box around terminal output.
- **Error Handling:** ``try`` / ``except`` guards against division by zero.

Next Steps
----------

Now that you have a working calculator, try extending it with a few practical
improvements:

- **Add more operations:** Use ``create_function`` to add operations such as
  exponentiation (``x ** y``) or modulo (``x % y``), and register them in
  ``menu.add_items``.
- **Handle invalid input or edge cases:** Check how your calculator behaves with
  unexpected values, and add validation or custom error messages where needed.
- **Organize into modules:** Move operations or input helpers into separate
  modules as your CLI grows.
