.. _working_with_matrices:

Working with Matrices
=====================

Create, transform, reshape, and render two-dimensional grids in the terminal
using ``prototools.matrix``.

Setup and Basic Inspection
--------------------------

Import the transformation, reshaping, and display helpers from
``prototools.matrix``:

.. code-block:: python

   from prototools.matrix import (
       anti_transpose,
       arange,
       flip_horizontal,
       flip_vertical,
       roll_cols,
       roll_rows,
       rotate_90_ccw,
       rotate_90_cw,
       rotate_180,
       show_matrix,
       to_column,
       to_row,
       to_spiral,
       to_spiral_ccw,
       transpose,
       zigzag,
   )

Generate a sequential :math:`3 \times 3` matrix with ``arange`` and render it
with ``show_matrix``:

.. math::

   M = \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}

.. code-block:: python

   M = arange(3, 3)
   show_matrix(M)

.. code-block:: text

   ┌────┬────┬────┐
   │ 1  │ 2  │ 3  │
   ├────┼────┼────┤
   │ 4  │ 5  │ 6  │
   ├────┼────┼────┤
   │ 7  │ 8  │ 9  │
   └────┴────┴────┘

Every transformation function returns a new matrix without mutating ``M``, so
you can safely chain calls or reuse the original grid.

Transformation Overview
-----------------------

Visual reference of each transformation applied to :math:`M`:

Flipping and Transposing
~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{flip\_vertical}}
   \begin{bmatrix}
   7 & 8 & 9 \\
   4 & 5 & 6 \\
   1 & 2 & 3
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{flip\_horizontal}}
   \begin{bmatrix}
   3 & 2 & 1 \\
   6 & 5 & 4 \\
   9 & 8 & 7
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{transpose}}
   \begin{bmatrix}
   1 & 4 & 7 \\
   2 & 5 & 8 \\
   3 & 6 & 9
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{anti\_transpose}}
   \begin{bmatrix}
   9 & 6 & 3 \\
   8 & 5 & 2 \\
   7 & 4 & 1
   \end{bmatrix}

Rotating Matrices
~~~~~~~~~~~~~~~~~

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{rotate\_90\_cw}}
   \begin{bmatrix}
   7 & 4 & 1 \\
   8 & 5 & 2 \\
   9 & 6 & 3
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{rotate\_90\_ccw}}
   \begin{bmatrix}
   3 & 6 & 9 \\
   2 & 5 & 8 \\
   1 & 4 & 7
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{rotate\_180}}
   \begin{bmatrix}
   9 & 8 & 7 \\
   6 & 5 & 4 \\
   3 & 2 & 1
   \end{bmatrix}

Reshaping and Shifting Elements
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{to\_column}}
   \begin{bmatrix}
   1 \\ 2 \\ 3 \\ 4 \\ 5 \\ 6 \\ 7 \\ 8 \\ 9
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{to\_row}}
   \begin{bmatrix}
   1 & 2 & 3 & 4 & 5 & 6 & 7 & 8 & 9
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{roll\_rows}}
   \begin{bmatrix}
   7 & 8 & 9 \\
   1 & 2 & 3 \\
   4 & 5 & 6
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{roll\_cols}}
   \begin{bmatrix}
   3 & 1 & 2 \\
   6 & 4 & 5 \\
   9 & 7 & 8
   \end{bmatrix}

Traversal Patterns
~~~~~~~~~~~~~~~~~~

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{zigzag}}
   \begin{bmatrix}
   1 & 2 & 3 \\
   6 & 5 & 4 \\
   7 & 8 & 9
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{to\_spiral}}
   \begin{bmatrix}
   1 & 2 & 3 \\
   8 & 9 & 4 \\
   7 & 6 & 5
   \end{bmatrix}

.. math::

   \begin{bmatrix}
   1 & 2 & 3 \\
   4 & 5 & 6 \\
   7 & 8 & 9
   \end{bmatrix}
   \xrightarrow{\text{to\_spiral\_ccw}}
   \begin{bmatrix}
   1 & 8 & 7 \\
   2 & 9 & 6 \\
   3 & 4 & 5
   \end{bmatrix}

Flipping and Transposing
------------------------

Mirror rows, columns, or diagonals depending on the axis of symmetry:

.. list-table:: Reflections and Transpositions
   :header-rows: 1

   * - Operation
     - Code
     - Output
   * - Reverse row order (vertical flip)
     - .. code-block:: python

          show_matrix(flip_vertical(M))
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

          show_matrix(flip_horizontal(M))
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

          show_matrix(transpose(M))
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

          show_matrix(anti_transpose(M))
          # [[9, 6, 3], [8, 5, 2], [7, 4, 1]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 9  │ 6  │ 3  │
          ├────┼────┼────┤
          │ 8  │ 5  │ 2  │
          ├────┼────┼────┤
          │ 7  │ 4  │ 1  │
          └────┴────┴────┘

Rotating Matrices
-----------------

Rotate a matrix in 90-degree increments clockwise, counter-clockwise, or by a
full half-turn:

.. list-table:: Rotations
   :header-rows: 1

   * - Operation
     - Code
     - Output
   * - Rotate 90° clockwise
     - .. code-block:: python

          show_matrix(rotate_90_cw(M))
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

          show_matrix(rotate_90_ccw(M))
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

          show_matrix(rotate_180(M))
          # [[9, 8, 7], [6, 5, 4], [3, 2, 1]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 9  │ 8  │ 7  │
          ├────┼────┼────┤
          │ 6  │ 5  │ 4  │
          ├────┼────┼────┤
          │ 3  │ 2  │ 1  │
          └────┴────┴────┘

Reshaping and Shifting Elements
-------------------------------

Flatten a 2D grid into a single row or column, or shift rows and columns
circularly:

.. list-table:: Reshaping and Circular Rolls
   :header-rows: 1

   * - Operation
     - Code
     - Output
   * - Flatten into a single column
     - .. code-block:: python

          show_matrix(to_column(M))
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

          show_matrix(to_row(M))
          # [[1, 2, 3, 4, 5, 6, 7, 8, 9]]
     - .. code-block:: text

          ┌────┬────┬────┬────┬────┬────┬────┬────┬────┐
          │ 1  │ 2  │ 3  │ 4  │ 5  │ 6  │ 7  │ 8  │ 9  │
          └────┴────┴────┴────┴────┴────┴────┴────┴────┘
   * - Shift rows down by 1 (circular roll)
     - .. code-block:: python

          show_matrix(roll_rows(M))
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

          show_matrix(roll_cols(M))
          # [[3, 1, 2], [6, 4, 5], [9, 7, 8]]
     - .. code-block:: text

          ┌────┬────┬────┐
          │ 3  │ 1  │ 2  │
          ├────┼────┼────┤
          │ 6  │ 4  │ 5  │
          ├────┼────┼────┤
          │ 9  │ 7  │ 8  │
          └────┴────┴────┘

Traversal Patterns (Zig-Zag and Spirals)
----------------------------------------

Reorder elements along alternating rows or spiral paths while preserving the
grid dimensions:

.. list-table:: Traversal Rearrangements
   :header-rows: 1

   * - Operation
     - Code
     - Output
   * - Alternate direction on odd rows (snake / zig-zag)
     - .. code-block:: python

          show_matrix(zigzag(M))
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

          show_matrix(to_spiral(M))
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

          show_matrix(to_spiral_ccw(M))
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

   - :doc:`../index` — Browse other task-oriented guides and how-tos.
