Terminal User Interfaces
========================

Quick recipes for drawing cards on a ``Canvas`` and building interactive
screen canvases with ``prototools.tui``.

Canvas and TextCard
-------------------

Render a rounded text card inside a fixed-size ``Canvas``:

.. literalinclude:: ../../../../examples/recipes/tui_canvas_textcard.py
   :language: python
   :caption: examples/recipes/tui_canvas_textcard.py

Canvas and UmlCard
------------------

Inspect class attributes and methods with ``retrieve_attributes`` and
``retrieve_methods``, then draw ``UmlCard`` diagrams on a ``Canvas``:

.. literalinclude:: ../../../../examples/recipes/tui_canvas_umlcard.py
   :language: python
   :caption: examples/recipes/tui_canvas_umlcard.py

Figure and ScreenCanvas
-----------------------

Subclass ``Figure`` and ``ScreenCanvas`` to position colored elements and move
them interactively in the terminal:

.. literalinclude:: ../../../../examples/recipes/tui_figure_screencanvas.py
   :language: python
   :caption: examples/recipes/tui_figure_screencanvas.py

.. seealso::

   - :doc:`../index` — Browse other task-oriented guides and recipes.
