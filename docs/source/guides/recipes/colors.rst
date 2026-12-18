Colors and Styling
==================

Customize terminal output using colors, text modifiers, and advanced color
palettes provided by ``prototools``.

Standard Colors
---------------

Apply standard terminal colors to improve the readability of console output.

.. literalinclude:: ../../../../examples/recipes/colors_standard_colors.py

Using Truecolor & Hex Colors
----------------------------

Use 24-bit Truecolor hex codes via ``create_color`` and palettes such as
Tailwind CSS, Gruvbox, or Solarized:

.. literalinclude:: ../../../../examples/recipes/colors_truecolor.py

Palettes, Themes, and Styles
----------------------------

Combine built-in palettes (such as Tailwind CSS, Gruvbox, and Solarized),
loaded themes via ``color_theme``, and custom styles with ``create_color``:

Use ``create_color`` to define custom foreground colors, background colors, and
text modifiers.
You can also access palette colors directly or retrieve built-in themes with
``color_theme``.

.. literalinclude:: ../../../../examples/recipes/colors_palette_themes.py

Custom TOML Themes
------------------

Load custom color themes from TOML files alongside built-in thems:

.. literalinclude:: ../../../../examples/recipes/theme_rose_pine.toml
   :language: toml
   :caption: theme_rose_pine.toml

.. literalinclude:: ../../../../examples/recipes/colors_custom_themes.py
   :caption: main.py
