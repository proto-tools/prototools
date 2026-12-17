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

M = arange(3, 3)

# ------------------------------------------------------------------------ Base

# Original matrix (identity)
# [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
show_matrix(M)

# ------------------------------------------------ Reflections & Transpositions

# Reverse row order (vertical flip)
# [[7, 8, 9], [4, 5, 6], [1, 2, 3]]
show_matrix(flip_vertical(M))

# Reverse column order (horizontal flip)
# [[3, 2, 1], [6, 5, 4], [9, 8, 7]]
show_matrix(flip_horizontal(M))

# Reflect across main diagonal (transpose)
# [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
show_matrix(transpose(M))

# Reflect across secondary diagonal (anti-transpose)
# [[9, 6, 3], [8, 5, 2], [7, 4, 1]]
show_matrix(anti_transpose(M))

# ------------------------------------------------------------------- Rotations

# Rotate 90° clockwise
# [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
show_matrix(rotate_90_cw(M))

# Rotate 90° counter-clockwise
# [[3, 6, 9], [2, 5, 8], [1, 4, 7]]
show_matrix(rotate_90_ccw(M))

# Rotate 180°
# [[9, 8, 7], [6, 5, 4], [3, 2, 1]]
show_matrix(rotate_180(M))

# ---------------------------------------------------------- Reshaping & Shifts

# Flatten into a single column
# [[1], [2], [3], [4], [5], [6], [7], [8], [9]]
show_matrix(to_column(M))

# Flatten into a single row
# [[1, 2, 3, 4, 5, 6, 7, 8, 9]]
show_matrix(to_row(M))

# Shift rows down by 1 (circular roll)
# [[7, 8, 9], [1, 2, 3], [4, 5, 6]]
show_matrix(roll_rows(M))

# Shift columns right by 1 (circular roll)
# [[3, 1, 2], [6, 4, 5], [9, 7, 8]]
show_matrix(roll_cols(M))

# ----------------------------------------------------------- Traversal Layouts

# Alternate direction on odd rows (snake / zig-zag)
# [[1, 2, 3], [6, 5, 4], [7, 8, 9]]
show_matrix(zigzag(M))

# Arrange elements in a clockwise spiral
# [[1, 2, 3], [8, 9, 4], [7, 6, 5]]
show_matrix(to_spiral(M))

# Arrange elements in a counter-clockwise spiral
# [[1, 8, 7], [2, 9, 6], [3, 4, 5]]
show_matrix(to_spiral_ccw(M))
