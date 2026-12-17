.. _building_a_temperature_converter:

Building a Temperature Converter
================================

In this tutorial, you will build an interactive command-line temperature
converter using ``Menu`` from ``prototools``.

This example demonstrates how to combine typed numeric input, reusable conversion
functions, callable menu actions, and menu customization to create a practical
terminal application.

.. admonition:: What You Will Learn

   By the end of this tutorial, you will be able to:

   - Collect and validate floating-point values using ``float_input``.
   - Define reusable temperature conversion functions.
   - Use Callable to annotate functions passed as arguments.
   - Configure menu appearance with titles, colors, borders, and messages.
   - Register menu actions using functions, lambda, and positional arguments.
   - Start an interactive application with ``menu.run()``.


Setup
-----

Create ``temperature_converter.py`` and import the required modules:

.. code-block:: python

   from collections.abc import Callable

   from prototools.inputs import float_input
   from prototools.menu import Menu

Collecting User Input
---------------------

Define ``get_user_input`` to prompt the user for a temperature, apply a
conversion function, and display the result.

Use ``float_input`` instead of Python's built-in ``input()`` to collect a
floating-point value:

.. code-block:: python

   def get_user_input(message: str, function: Callable[[float], float | None]) -> None:
       print(function(float_input(message)))

Defining Conversion Functions
-----------------------------

Create two independent functions to handle the temperature conversions.

Each function receives a numeric value and returns the converted temperature:

.. code-block:: python

   def fahrenheit_to_celsius(value: float) -> float:
       return (value - 32) * (5 / 9)


   def celsius_to_fahrenheit(value: float) -> float:
       return (value * 9 / 5) + 32

Keeping conversion logic separate from user interaction makes these functions
easy to reuse in other parts of the application.

Building the Interactive Menu
-----------------------------

Create a ``Menu`` instance and customize its appearance using the available
configuration options.

Menu actions can be registered directly through the ``items`` argument.
Each item associates a label with a callable that executes when the option is
selected.

.. code-block:: python
   :emphasize-lines: 2-10, 25

   def main() -> None:
       menu = Menu(
           title="Temperature Converter",
           prologue="Converter",
           color="yellow",
           color_select="red",
           border="double",
           epilogue="Sample text",
           footer="2026",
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
                   "°C to °F (with custom message)",
                   lambda: get_user_input("> ", lambda x: print(celsius_to_fahrenheit(x))),
               ),
               ("°C to °F (with fixed value 2)", lambda x: celsius_to_fahrenheit(x), (2,)),
           ),
       )
       menu.run()

Source Code
-----------

.. literalinclude:: ../../../examples/tutorials/converter.py
   :caption: examples/tutorials/converter.py

Conclusion
----------

You built a customized terminal menu for temperature conversion:

- **Inputs:** float_input collects floating-point values from the user.
- **Conversions:** Implemented Fahrenheit and Celsius formulas in reusable
  functions.
- **Menu Styling:** Configured ``title``, ``prologue``, ``epilogue``, ``footer``,
  ``color``, ``color_select``, and ``border``.
- **Menu Actions:** Register callbacks using lambda and pass positional
  arguments to menu functions.
- **Execution:** Started the interactive loop with ``menu.run()``.

Next Steps
----------

Try extending the converter with these improvements:

- **Add Kelvin conversions:** Add ``celsius_to_kelvin`` and
  ``kelvin_to_celsius`` functions and register them in ``items``.
- **Handle non-numeric input:** Catch ``ValueError`` around ``float(input(...))``
  so invalid entries show a friendly message instead of crashing.
- **Standardize output formatting:** Use ``textbox`` from ``prototools.utils``
  to frame converted temperature outputs consistently.
- **Add conversion history:** Keep track of previous conversions and display
  them when requested.
