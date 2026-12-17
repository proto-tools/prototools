Menu
====

Build interactive command-line menus with ``prototools``.
These recipes demonstrate how to create menus, register actions, organize nested
navigation, pass arguments to functions, and retrieve return values.

Creating a Minimal Menu
-----------------------

Create an interactive menu with ``Menu`` and register actions using
``add_item``. This is the simplest way to build a menu that executes functions
when an option is selected.

.. literalinclude:: ../../../../examples/recipes/menu_minimal.py

Creating a Menu with Composer
-----------------------------

Use ``Composer`` to generate a structured menu layout without creating an
interactive menu.
Customize its title, subtitle, prologue, and epilogue to present application
information or introductory content.

.. literalinclude:: ../../../../examples/recipes/menu_composer.py

Passing Arguments to Menu Actions
---------------------------------

Register functions that require positional or keyword arguments.
You can also organize related actions into nested menus using ``add_submenu``.

.. literalinclude:: ../../../../examples/recipes/menu_with_args.py

Working with Return Values
--------------------------

Menu actions can return values that are collected by ``menu.run()``.
Use ``FunctionItem`` to define actions and retrieve their results after the menu
finishes execution.

.. literalinclude:: ../../../../examples/recipes/menu_switch_on_off.py

Retrieving Menu Results
-----------------------

Capture the return value of a selected action through ``menu.run()``.
This is useful when menu selections need to pass information back to the main
application.

.. literalinclude:: ../../../../examples/recipes/menu_with_return_value.py
