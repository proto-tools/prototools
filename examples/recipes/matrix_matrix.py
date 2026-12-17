from prototools.colors import magenta
from prototools.matrix import matrix, show_matrix

M = matrix(2, 3, precision=2, rnd=True)
show_matrix(M, index=True)

show_matrix(
    [
        [1, 23, 3, 32],
        [3, 3, 3, 333],
        [1, 1, 1, 1],
    ],
    color=magenta,
    index=True,
)
