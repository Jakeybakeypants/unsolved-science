from itertools import combinations
from math import comb


def monochromatic_counts(n, red_edge):
    red = [[i != j and red_edge(i, j) for j in range(n)] for i in range(n)]
    counts = [0, 0]
    for vertices in combinations(range(n), 5):
        red_pairs = sum(red[i][j] for i, j in combinations(vertices, 2))
        if red_pairs == 10:
            counts[0] += 1
        elif red_pairs == 0:
            counts[1] += 1
    return tuple(counts)


def cycle_product(i, j):
    a, b = divmod(i, 5)
    c, d = divmod(j, 5)
    step = (b - d) % 5 if a == c else (a - c) % 5
    return step in (1, 4)


def red_extension(i, j):
    return 25 in (i, j) or cycle_product(i, j)


squares = {k * k % 29 for k in range(1, 29)}
checks = [
    ('25-vertex lower-bound witness', 25, cycle_product, (0, 0)),
    ('26-vertex coloring with a monochromatic K5', 26, red_extension, (125, 0)),
    ('26-vertex counterexample to the upper bound', 26, lambda i, j: (i - j) % 29 in squares, (0, 0)),
]
for label, n, coloring, expected in checks:
    counts = monochromatic_counts(n, coloring)
    assert counts == expected, (label, counts)
    print(f'{label}: {comb(n, 5)} vertex sets checked; red K5={counts[0]}, blue K5={counts[1]}')
print('Exact checks of the first two artifacts do not prove R(5,5)=26: the third coloring refutes R(5,5)<=26.')
