Components
==========

Build structured and visually appealing terminal interfaces using the components
provided by ``prototools``.

These recipes demonstrate how to organize console output using reusable layout
components, customize component styles, and combine headers, text, and footers
to create consistent terminal presentations.

Building Layouts with Box
-------------------------

Use ``Box`` and related components to organize content inside structured
terminal layouts.
Customize borders, spacing, and visual styles to create readable console
interfaces.

.. literalinclude:: ../../../../examples/recipes/components_box.py

Creating Decorative Boxes
-------------------------

Use ``OrnateBox`` to create visually distinctive terminal boxes with
customizable titles, content, and footers.

Combine text alignment, color palettes, and border styles to create decorative
frames using terminal box-drawing characters.

.. literalinclude:: ../../../../examples/recipes/components_ornate.py

Building Console Components
---------------------------

Compose terminal interfaces using individual components such as ``Header``,
``Text``, and ``Footer``.

Use ``Style`` to customize component appearance, combine color helpers with
text content, and control text alignment and decorative borders.

.. literalinclude:: ../../../../examples/recipes/components_manual.py
