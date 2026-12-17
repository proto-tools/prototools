Tutorials
=========

Step-by-step guides showing how to combine ``prototools`` modules into
practical command-line tools. Shared environment setup, entry points, and run
commands are grouped here so each guide stays focused on its core workflow.

.. toctree::
   :hidden:
   :maxdepth: 1

   building_an_interactive_calculator
   building_a_temperature_converter
   building_a_math_solver
   building_an_interactive_explorer
   building_a_receipt_generator
   building_a_terminal_jukebox

What You Will Build
-------------------

- :doc:`building_an_interactive_calculator`: Combine ``Menu``, ``float_input``,
  ``create_function``, and ``textbox`` into an interactive calculator with error
  handling.
- :doc:`building_a_temperature_converter`: Customize ``Menu`` layout and
  appearance (``title``, ``prologue``, ``epilogue``, ``footer``, colors, and
  ``border``) with Fahrenheit and Celsius conversions.
- :doc:`building_a_math_solver`: Read integers with ``int_input`` and run
  square-root, quadratic-root, and triangle-area calculations via
  ``menu.add_items``.
- :doc:`building_an_interactive_explorer`: Build a nested CLI browser using
  ``SubmenuItem``, ``FunctionItem``, color helpers, and ``Box`` / ``OrnateBox``.
- :doc:`building_a_receipt_generator`: Combine ``choice_input``, ``int_input``,
  ``NamedTuple`` models, ``banner``, ``Table``, and ``text_align`` to validate
  orders, calculate taxes, and format receipts.
  taxes, and generate formatted receipts.
- :doc:`building_a_terminal_jukebox`: Build a terminal jukebox simulation using
  ``ProtoDB``, ``TypedDict``, ``Menu``, color helpers, and ``progressbar`` to
  load a music library, navigate available tracks, and display playback progress.

Environment Setup
-----------------

Install ``prototools`` in your project environment using ``uv``:

.. code-block:: console

   uv add prototools

Entry Point
-----------

Add the standard execution guard at the bottom of each tutorial script so it
runs directly when invoked:

.. code-block:: python

   if __name__ == "__main__":
       main()

Source Code Reference
---------------------

Full runnable scripts for every guide live under `examples/tutorials/`_.

.. _examples/tutorials/: https://github.com/proto-tools/prototools/main/tree/examples/tutorials/

Execution
---------

Execute any tutorial script from the terminal using ``uv``:

.. code-block:: console

   uv run examples/tutorials/<script_name>.py

Follow the prompts or menu options to interact with each application.

.. seealso::

   - :doc:`../guides/index` — Browse task-oriented how-tos and recipes.
   - :doc:`../explanation/index` — Read architectural and design notes.
   - :doc:`../modules` — Explore the full API reference.
