.. _explanation_architecture_and_design:

Architecture and Design
=======================

**ProtoTools** is organized as a modular toolkit for building interactive
command-line interfaces (CLIs) and terminal user interfaces (TUIs) without
forcing a monolithic framework.

Rather than putting all terminal behavior into a single module, functionality
is split by responsibility so you can import only what an application needs—such
as typed prompts, menus, styling, layouts, or lightweight data storage—and
extend individual layers cleanly.

.. hint::

   If you are looking for step-by-step hands-on guides, see :doc:`../tutorials/index`.
   For runnable task-oriented snippets, see :doc:`../guides/index`.

Why a Modular ``src`` Layout
----------------------------

The repository uses a ``src`` layout (`src/prototools/`) to separate package
code from documentation, runnable examples, and automated tests.

This separation helps keep imports explicit during development and makes the
distribution layout match what gets installed from PyPI or ``uv``.

.. note::

   Installation commands, quick-start snippets, and test execution instructions
   live in :doc:`../index` and :doc:`../guides/index` rather than this architectural
   overview.

How the Layers Fit Together
---------------------------

A typical ``prototools`` application composes independent layers rather than
inheriting from a rigid base class:

- **Input and validation:** ``inputs`` and ``validators`` gather typed values and
  enforce constraints, while ``keyboard`` handles low-level key events and
  navigation.
- **Navigation and rendering:** ``menu`` builds interactive menus on top of
  prompts and items, while ``components``, ``colors``, and ``tui`` handle
  borders, tables, styles, canvases, and screen updates.
- **State, data, and utilities:** ``models`` provides lightweight data
  structures (``Maybe``, ``RangeDict``, ``Tree``), ``databases`` offers simple
  persistence helpers, and ``utils`` groups terminal, text, iteration, and
  timing helpers.

High-Level Repository Layout
----------------------------

.. code-block:: text
   :emphasize-lines: 7-18

   prototools/
   ├── docs/source/        # Sphinx documentation, tutorials, and examples
   ├── examples/           # Runnable CLI and TUI scripts
   ├── src/prototools/
   │   ├── __init__        # Package initialization and public API
   │   ├── __main__        # Command-line entry point and project scaffolding
   │   ├── colors/         # Color helpers, Truecolor, Tailwind palette, and TOML themes
   │   ├── components/     # Borders, styles, boxes, layouts, tables, and widgets
   │   ├── core/           # Screen abstraction, constants, decorators, and progress bars
   │   ├── databases/      # Lightweight protoDB and protoSQLite helpers
   │   ├── inputs/         # Typed prompts (int, str, bool, choice, menu, password, regex)
   │   ├── keyboard/       # Key reading, action mapping, and arrow navigation
   │   ├── matrix/         # 2D matrix generation, display, and transformations
   │   ├── menu/           # Interactive menu builder, composer, items, and runner
   │   ├── models/         # Data structures (Maybe, RangeDict, Tree)
   │   ├── tui/            # Composable Canvas, ScreenCanvas, figures, and cards
   │   ├── utils/          # ANSI terminal helpers, formatting, iteration, and timing
   │   └── validators/     # Reusable input and value validators
   └── tests/              # pytest unit test suite mirroring each package

Package Responsibilities
------------------------

Each subpackage under ``src/prototools/`` isolates a distinct concern so
input parsing, validation, visual rendering, and interaction flow can evolve
independently:

.. list-table::
   :header-rows: 1

   - - Package
     - Responsibility
   - - ``colors``
     - Color manipulation, terminal colorization, Truecolor support, Tailwind-inspired palettes, and TOML-based themes.
   - - ``components``
     - Reusable terminal components, including borders, layouts, boxes, styles, tables, and widgets.
   - - ``core``
     - Core runtime functionality, including screen abstractions, constants, decorators, GUI utilities, letters, and progress bars.
   - - ``databases``
     - Lightweight database utilities through protoDB and protoSQLite.
   - - ``inputs``
     - Typed interactive prompts for strings, integers, floats, booleans, dates, times, passwords, choices, URLs, and other input types.
   - - ``keyboard``
     - Keyboard event handling, key reading, action mapping, and navigation.
   - - ``matrix``
     - Matrix representation, box-drawing display, and 2D grid transformations.
   - - ``menu``
     - Interactive menu composition, menu items, prompts, and execution.
   - - ``models``
     - Reusable data structures, including Maybe, RangeDict, and Tree.
   - - ``tui``
     - Terminal UI composition through canvases, screen canvases, models, figures, and cards.
   - - ``utils``
     - General-purpose utilities for terminal handling, formatting, data processing, iteration, and timing.
   - - ``validators``
     - Reusable validation tools for strings, numbers, dates, times, email addresses, URLs, choices, and other values.

Source Tree Reference
---------------------

.. code-block:: text
   :emphasize-lines: 5,23,31,39,43,63,69,74,81,86,92,104

   prototools/
   ├── src/prototools/
   │   ├── __init__.py
   │   ├── __main__.py
   │   ├── colors/
   │   │   ├── __init__.py
   │   │   ├── base.py
   │   │   ├── colorize.py
   │   │   ├── tailwind.py
   │   │   └── themes
   │   │       ├── ayu.toml
   │   │       ├── cobalt2.toml
   │   │       ├── default.toml
   │   │       ├── ember.toml
   │   │       ├── everforest.toml
   │   │       ├── github_dark.toml
   │   │       ├── gruvbox_dark_hard.toml
   │   │       ├── kanagawa_dragon.toml
   │   │       ├── material_dark.toml
   │   │       ├── monokai_pro.toml
   │   │       ├── solarized_dark_patched.toml
   │   │       └── tokyonight_night.toml
   │   ├── components/
   │   │   ├── __init__.py
   │   │   ├── base.py
   │   │   ├── layout.py
   │   │   ├── ornate.py
   │   │   ├── style.py
   │   │   ├── table.py
   │   │   └── widgets.py
   │   ├── core/
   │   │   ├── __init__.py
   │   │   ├── constants.py
   │   │   ├── decorators.py
   │   │   ├── gui.py
   │   │   ├── letters.py
   │   │   ├── progressbar.py
   │   │   └── screen.py
   │   ├── databases/
   │   │   ├── __init__.py
   │   │   ├── protodb.py
   │   │   └── protosqlite.py
   │   ├── inputs/
   │   │   ├── __init__.py
   │   │   ├── base.py
   │   │   ├── bool.py
   │   │   ├── choice.py
   │   │   ├── custom.py
   │   │   ├── date.py
   │   │   ├── email.py
   │   │   ├── float.py
   │   │   ├── int.py
   │   │   ├── menu.py
   │   │   ├── month.py
   │   │   ├── password.py
   │   │   ├── regex.py
   │   │   ├── roman.py
   │   │   ├── string.py
   │   │   ├── time.py
   │   │   ├── url.py
   │   │   ├── week.py
   │   │   └── yes_no.py
   │   ├── keyboard/
   │   │   ├── __init__.py
   │   │   ├── base.py
   │   │   ├── navigation.py
   │   │   ├── typing.py
   │   │   └── windows.py
   │   ├── matrix
   │   │   ├── __init__.py
   │   │   ├── base.py
   │   │   ├── display.py
   │   │   └── transforms.py
   │   ├── menu/
   │   │   ├── __init__.py
   │   │   ├── composer.py
   │   │   ├── items.py
   │   │   ├── menu.py
   │   │   ├── prompt.py
   │   │   └── runner.py
   │   ├── models/
   │   │   ├── __init__.py
   │   │   ├── maybe.py
   │   │   ├── rangedict.py
   │   │   └── tree.py
   │   ├── tui/
   │   │   ├── __init__.py
   │   │   ├── canvas.py
   │   │   ├── cards.py
   │   │   ├── models.py
   │   │   └── screen.py
   │   ├── utils/
   │   │   ├── __init__.py
   │   │   ├── data.py
   │   │   ├── files.py
   │   │   ├── format.py
   │   │   ├── functions.py
   │   │   ├── iterables.py
   │   │   ├── loop.py
   │   │   ├── mvc.py
   │   │   ├── terminal.py
   │   │   ├── text.py
   │   │   └── timing.py
   │   └── validators/
   │       ├── __init__.py
   │       ├── base.py
   │       ├── bool.py
   │       ├── choices.py
   │       ├── date.py
   │       ├── datetime.py
   │       ├── decorators.py
   │       ├── email.py
   │       ├── month.py
   │       ├── number.py
   │       ├── regex.py
   │       ├── roman.py
   │       ├── string.py
   │       ├── time.py
   │       ├── url.py
   │       ├── week.py
   │       └── yes_no.py
   └── tests/


Documentation, Examples and Tests
---------------------------------

Supporting directories keep reference material, executable usage samples, and
verification suites aligned with the library:

.. code-block:: text
   :emphasize-lines: 2,3,5

   prototools/
   ├── docs/source/        # Sphinx documentation, tutorials, and examples
   ├── examples/           # Runnable CLI and TUI scripts
   ├── src/prototools/
   └── tests/              # pytest unit test suite mirroring each package

- **Documentation** (``docs/``): Sphinx sources, configuration, tutorials, and
  module reference pages.
- **Examples** (``examples/``): Runnable CLI and TUI scripts under
  ``examples/`` demonstrating real usage patterns.
- **Tests** (``tests/``): Automated ``pytest`` suite organized alongside the
  package modules to verify behavior and prevent regressions.

.. seealso::

   - :doc:`../tutorials/index` — Follow step-by-step interactive tutorials.
   - :doc:`../guides/index` — Explore practical examples and quick-start scripts.
   - :doc:`../modules` — Browse the full API reference.
