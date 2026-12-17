Models
======

Quick recipes for structured data models and range-based lookups using
``prototools.models``.

RangeDict
---------

Map exact keys and numeric intervals (including open upper bounds like
``float("inf")``) to values with ``RangeDict``, paired with ``TypedDict`` and
``NamedTuple`` for clear evaluation workflows:

.. literalinclude:: ../../../../examples/recipes/models_rangedict.py
   :language: python
   :caption: examples/recipes/models_rangedict.py

.. seealso::

   - :doc:`../index` — Browse other task-oriented guides and recipes.
   - :doc:`../../explanation/architecture_and_design` — See how ``models`` fits
     into ``prototools``.
