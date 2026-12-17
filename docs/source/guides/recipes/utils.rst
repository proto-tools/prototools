Utils
=====

Quick recipes for batch iteration, column rendering, and display helpers using
``prototools.utils``.

Chunking Iterables
------------------

Split sequences into fixed-size batches with ``chunker``:

.. literalinclude:: ../../../../examples/recipes/utils_chunker.py
   :language: python
   :caption: examples/recipes/utils_chunker.py

Column Charts
-------------

Render vertical bar columns from numeric values with ``show_cols``:

.. literalinclude:: ../../../../examples/recipes/utils_show_cols.py
   :language: python
   :caption: examples/recipes/utils_show_cols.py

Banner Letters and Panels
-------------------------

Draw large block letters with ``write_letters`` and frame text with ``panel``:

.. literalinclude:: ../../../../examples/recipes/utils_write_letters.py
   :language: python
   :caption: examples/recipes/utils_write_letters.py

.. seealso::

   - :doc:`../index` — Browse other task-oriented guides and recipes.
   - :doc:`../../explanation/architecture_and_design` — See how ``utils`` fits
     into ``prototools``.
