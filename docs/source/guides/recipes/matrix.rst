Matrix Transformations
======================

Quick reference for transforming a :math:`3 \times 3` matrix and rendering it in the terminal
with ``prototools.matrix``.

Setup
-----

.. code-block:: python

   from prototools.matrix import *

   xs = arange(3, 3)

Transformations
---------------

.. list-table:: Matrix Transformations on ``arange(3, 3)``
   :header-rows: 1

   * - Transformation
     - Code
     - Output
   * - Original matrix (3x3 sequential)
     - .. code-block:: python

          show_matrix(xs)
          # [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 1  │ 2  │ 3  │
          ├────┼────┼────┤
          │ 4  │ 5  │ 6  │
          ├────┼────┼────┤
          │ 7  │ 8  │ 9  │
          └────┴────┴────┘
   * - Reverse row order (vertical flip)
     - .. code-block:: python

          show_matrix(flip_vertical(xs))
          # [[7, 8, 9], [4, 5, 6], [1, 2, 3]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 7  │ 8  │ 9  │
          ├────┼────┼────┤
          │ 4  │ 5  │ 6  │
          ├────┼────┼────┤
          │ 1  │ 2  │ 3  │
          └────┴────┴────┘
   * - Reverse column order (horizontal flip)
     - .. code-block:: python

          show_matrix(flip_horizontal(xs))
          # [[3, 2, 1], [6, 5, 4], [9, 8, 7]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 3  │ 2  │ 1  │
          ├────┼────┼────┤
          │ 6  │ 5  │ 4  │
          ├────┼────┼────┤
          │ 9  │ 8  │ 7  │
          └────┴────┴────┘
   * - Reflect across main diagonal (transpose)
     - .. code-block:: python

          show_matrix(transpose(xs))
          # [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 1  │ 4  │ 7  │
          ├────┼────┼────┤
          │ 2  │ 5  │ 8  │
          ├────┼────┼────┤
          │ 3  │ 6  │ 9  │
          └────┴────┴────┘
   * - Reflect across secondary diagonal (anti-transpose)
     - .. code-block:: python

          show_matrix(anti_transpose(xs))
          # [[9, 6, 3], [8, 5, 2], [7, 4, 1]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 9  │ 6  │ 3  │
          ├────┼────┼────┤
          │ 8  │ 5  │ 2  │
          ├────┼────┼────┤
          │ 7  │ 4  │ 1  │
          └────┴────┴────┘
   * - Rotate 90° clockwise
     - .. code-block:: python

          show_matrix(rotate_90_cw(xs))
          # [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 7  │ 4  │ 1  │
          ├────┼────┼────┤
          │ 8  │ 5  │ 2  │
          ├────┼────┼────┤
          │ 9  │ 6  │ 3  │
          └────┴────┴────┘
   * - Rotate 90° counter-clockwise
     - .. code-block:: python

          show_matrix(rotate_90_ccw(xs))
          # [[3, 6, 9], [2, 5, 8], [1, 4, 7]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 3  │ 6  │ 9  │
          ├────┼────┼────┤
          │ 2  │ 5  │ 8  │
          ├────┼────┼────┤
          │ 1  │ 4  │ 7  │
          └────┴────┴────┘
   * - Rotate 180°
     - .. code-block:: python

          show_matrix(rotate_180(xs))
          # [[9, 8, 7], [6, 5, 4], [3, 2, 1]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 9  │ 8  │ 7  │
          ├────┼────┼────┤
          │ 6  │ 5  │ 4  │
          ├────┼────┼────┤
          │ 3  │ 2  │ 1  │
          └────┴────┴────┘
   * - Flatten into a single column
     - .. code-block:: python

          show_matrix(to_column(xs))
          # [
          #     [1],
          #     [2],
          #     [3],
          #     [4],
          #     [5],
          #     [6],
          #     [7],
          #     [8],
          #     [9],
          # ]
     - .. code-block:: text

          ┌────┐
          │ 1  │
          ├────┤
          │ 2  │
          ├────┤
          │ 3  │
          ├────┤
          │ 4  │
          ├────┤
          │ 5  │
          ├────┤
          │ 6  │
          ├────┤
          │ 7  │
          ├────┤
          │ 8  │
          ├────┤
          │ 9  │
          └────┘
   * - Flatten into a single row
     - .. code-block:: python

          show_matrix(to_row(xs))
          # [[1, 2, 3, 4, 5, 6, 7, 8, 9]]
     - .. code-block:: text

          ┌────┬────┬────┬────┬────┬────┬────┬────┬────┐
          │ 1  │ 2  │ 3  │ 4  │ 5  │ 6  │ 7  │ 8  │ 9  │
          └────┴────┴────┴────┴────┴────┴────┴────┴────┘
   * - Shift rows down by 1 (circular roll)
     - .. code-block:: python

          show_matrix(roll_rows(xs))
          # [[7, 8, 9], [1, 2, 3], [4, 5, 6]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 7  │ 8  │ 9  │
          ├────┼────┼────┤
          │ 1  │ 2  │ 3  │
          ├────┼────┼────┤
          │ 4  │ 5  │ 6  │
          └────┴────┴────┘
   * - Shift columns right by 1 (circular roll)
     - .. code-block:: python

          show_matrix(roll_cols(xs))
          # [[3, 1, 2], [6, 4, 5], [9, 7, 8]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 3  │ 1  │ 2  │
          ├────┼────┼────┤
          │ 6  │ 4  │ 5  │
          ├────┼────┼────┤
          │ 9  │ 7  │ 8  │
          └────┴────┴────┘
   * - Alternate direction on odd rows (snake / zig-zag)
     - .. code-block:: python

          show_matrix(zigzag(xs))
          # [[1, 2, 3], [6, 5, 4], [7, 8, 9]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 1  │ 2  │ 3  │
          ├────┼────┼────┤
          │ 6  │ 5  │ 4  │
          ├────┼────┼────┤
          │ 7  │ 8  │ 9  │
          └────┴────┴────┘
   * - Arrange elements in a clockwise spiral
     - .. code-block:: python

          show_matrix(to_spiral(xs))
          # [[1, 2, 3], [8, 9, 4], [7, 6, 5]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 1  │ 2  │ 3  │
          ├────┼────┼────┤
          │ 8  │ 9  │ 4  │
          ├────┼────┼────┤
          │ 7  │ 6  │ 5  │
          └────┴────┴────┘
   * - Arrange elements in a counter-clockwise spiral
     - .. code-block:: python

          show_matrix(to_spiral_ccw(xs))
          # [[1, 8, 7], [2, 9, 6], [3, 4, 5]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 1  │ 8  │ 7  │
          ├────┼────┼────┤
          │ 2  │ 9  │ 6  │
          ├────┼────┼────┤
          │ 3  │ 4  │ 5  │
          └────┴────┴────┘

Source Code
-----------

Full runnable script at ``examples/recipes/matrix_transforms.py``:

.. literalinclude:: ../../../../examples/recipes/matrix_transforms.py
   :language: python

.. seealso::

   - :doc:`../how-tos/working_with_matrices` — Step-by-step guide covering
     matrix creation, grouping transformations, and formatting workflows.
