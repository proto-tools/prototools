.. _building_a_math_solver:

Building a Math Solver CLI
==========================

In this tutorial, you will build an interactive command-line math solver using
``prototools`` to compute the square root of a sum, solve quadratic
equations (including complex roots via ``cmath.sqrt``), and calculate the area
of a triangle.

This guide shows how to collect integer inputs with ``int_input``, build a
reusable ``run`` runner with ``lambda`` and ``*prompts``, and register actions
with ``menu.add_items``.

.. admonition:: What You Will Learn

   By the end of this tutorial, you will be able to:

   - Prompt for integer values using ``int_input``.
   - Support complex and real square roots using ``cmath.sqrt``.
   - Factor repeated prompt-and-call logic into a higher-order ``run`` helper.
   - Register variable-argument menu actions with ``menu.add_items``.

Setup
-----

Create ``math_solver.py`` and import the required modules:

.. code-block:: python

   from cmath import sqrt

   from prototools.inputs import int_input
   from prototools.menu import Menu

Defining Math Helpers and the Runner
------------------------------------

Define ``roots``, ``triangle_area``, ``sqrt_sum``, and the higher-order ``run``
helper that collects an integer for each prompt and passes them to ``fn``:

.. code-block:: python

   def main():
       roots = lambda a, b, c: tuple(
           (-b + s * sqrt(b**2 - 4 * a * c)) / (2 * a) for s in (1, -1)
       )
       triangle_area, sqrt_sum = lambda b, h: b * h / 2, lambda x, y: sqrt(x + y)
       run = lambda fn, *prompts: lambda: print(fn(*(int_input(p) for p in prompts)))

Building the Interactive Menu
-----------------------------

Create a ``Menu``, bind each calculation with ``run(...)`` and its prompts via
``menu.add_items``, and start the interactive loop with ``menu.run()``:

.. code-block:: python
   :emphasize-lines: 7-8, 23-24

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

Source Code
-----------

.. literalinclude:: ../../../examples/tutorials/solver.py
   :caption: examples/tutorials/solver.py

Conclusion
----------

You built a compact math CLI with ``prototools``:

- **Integer Prompts:** Collected typed integers with ``int_input``.
- **Math Operations:** Implemented ``sqrt_sum``, ``roots`` (with ``cmath.sqrt``),
  and ``triangle_area``.
- **Runner Pattern:** Unpacked prompt arguments with ``*prompts`` inside
  ``run``.
- **Menu Flow:** Registered actions via ``menu.add_items`` and ran ``menu.run()``.

Next Steps
----------

Consider these extensions for your math solver:

- **Guard against zero in roots:** Check that ``a != 0`` before dividing
  by ``2 * a`` to avoid ``ZeroDivisionError``.
- **Support floating-point inputs:** Use ``float_input`` from
  ``prototools.inputs`` when decimal coefficients or dimensions are needed.
- **Format output cleanly:** Wrap printed results with ``textbox`` or ``Box``
  for clearer terminal output.
