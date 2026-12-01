from fractions import Fraction
from itertools import combinations
from math import isqrt


def squared_distances(vertices, norm_squared):
    assert all(sum(x * x for x in point) == norm_squared for point in vertices)
    return [
        Fraction(sum((x - y) ** 2 for x, y in zip(a, b)), norm_squared)
        for a, b in combinations(vertices, 2)
    ]


def coulomb_bounds(distances, scale):
    # Each integer square root is floor(scale / sqrt(q)).
    floors = [isqrt(scale**2 * q.denominator // q.numerator) for q in distances]
    return Fraction(sum(floors), scale), Fraction(sum(floors) + len(floors), scale)


square = squared_distances([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)], 1)
tetrahedron = squared_distances([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], 3)
assert sorted(square) == [2, 2, 2, 2, 4, 4]
assert tetrahedron == [Fraction(8, 3)] * 6

# For four unit vectors, the sum of squared pair distances is
# 16 minus the squared norm of their vector sum.
quadratic_lower_bound = 4 * len(square) - 4**2
square_quadratic = sum(4 - q for q in square)
assert square_quadratic == quadratic_lower_bound == 8

# The mean squared pair distance is at most 8/3. Jensen's inequality
# for the decreasing, convex function q**(-1/2) bounds Coulomb energy
# below by 6 / sqrt(8/3), attained by the tetrahedron.
scale = 10**8
square_low, square_high = coulomb_bounds(square, scale)
tetra_low, tetra_high = coulomb_bounds(tetrahedron, scale)
gap_low = square_low - tetra_high
assert gap_low > Fraction(154, 1000)

print(f'Quadratic repulsion: square energy = global minimum = {square_quadratic}')
print(f'Coulomb square energy lies in [{float(square_low):.8f}, {float(square_high):.8f}]')
print(f'Coulomb global minimum lies in [{float(tetra_low):.8f}, {float(tetra_high):.8f}]')
print(f'Exact lower bound on square Coulomb excess: {gap_low} > 0.154')
