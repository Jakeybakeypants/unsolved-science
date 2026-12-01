from fractions import Fraction
from itertools import product


def exact_rank(rows):
    matrix = [list(map(Fraction, row)) for row in rows]
    rank = 0
    for column in range(len(matrix[0])):
        pivot = next((i for i in range(rank, len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        for i in range(rank + 1, len(matrix)):
            factor = matrix[i][column] / matrix[rank][column]
            for j in range(column, len(matrix[0])):
                matrix[i][j] -= factor * matrix[rank][j]
        rank += 1
    return rank


def quartic(point):
    x, y, z, w = point
    return (x**4 - y**4 + z**4 - w**4) % 5


# The four partials are signed nonzero multiples of coordinate cubes.
# Their only common zero over the algebraic closure is the affine origin.
assert all(factor % 5 for factor in (4, -4, 4, -4))
roots = [a for a in range(5) if pow(a, 4, 5) == 1]
lines = list(product(roots, repeat=2))
line_points = []
for a, b in lines:
    # On this line the restricted quartic has these two coefficients.
    assert (a**4 - 1) % 5 == (b**4 - 1) % 5 == 0
    points = {(a, 1, b * t % 5, t) for t in range(5)} | {(0, 0, b, 1)}
    assert len(points) == 6 and all(quartic(point) == 0 for point in points)
    line_points.append(points)
assert len(lines) == len({frozenset(points) for points in line_points}) == 16

# Adjunction on the smooth quartic K3 gives line self-intersection -2.
# Distinct intersecting lines have distinct tangent directions and meet once.
intersection = [[-2 if i == j else len(left & right)
                 for j, right in enumerate(line_points)]
                for i, left in enumerate(line_points)]
assert all(intersection[i][j] == int(a == c or b == d)
           for i, (a, b) in enumerate(lines)
           for j, (c, d) in enumerate(lines) if i != j)
single_line_rank = exact_rank([[-2]])
full_rank = exact_rank(intersection)
assert single_line_rank == 1 and full_rank == 10
print('Surface over F_5: x^4 - y^4 + z^4 - w^4 = 0')
print(f'Exact one-line certificate rank: {single_line_rank}')
print(f'Exact intersection rank for {len(lines)} rational lines: {full_rank}')
print(f'Any claim that the one-line certificate spans is short by at least {full_rank - single_line_rank} dimensions.')