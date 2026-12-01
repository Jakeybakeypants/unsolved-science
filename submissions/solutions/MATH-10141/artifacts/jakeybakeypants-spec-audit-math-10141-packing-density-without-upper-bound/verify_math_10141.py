from fractions import Fraction
from itertools import permutations


def determinant(matrix):
    result = 0
    for order in permutations(range(4)):
        inversions = sum(order[i] > order[j] for i in range(4) for j in range(i + 1, 4))
        term = (-1) ** inversions
        for row, column in enumerate(order):
            term *= matrix[row][column]
        result += term
    return result


def main():
    # For unit balls on an axis-aligned rectangular grid, each axis spacing
    # must be at least 2. The product is minimized by the grid with spacing 2.
    grid_basis = [[2 * int(i == j) for j in range(4)] for i in range(4)]
    grid_covolume = abs(determinant(grid_basis))
    assert grid_covolume == 2 ** 4

    d4_basis = [(1, -1, 0, 0), (0, 1, -1, 0), (0, 0, 1, -1), (0, 0, 1, 1)]
    assert all(sum(vector) % 2 == 0 for vector in d4_basis)
    d4_unscaled_covolume = abs(determinant(d4_basis))
    assert d4_unscaled_covolume == 2
    # An integer vector of squared norm 1 has odd coordinate sum.
    # A basis vector attains squared norm 2, so this is the exact minimum.
    minimum_squared_norm = 2
    assert sum(coordinate ** 2 for coordinate in d4_basis[0]) == minimum_squared_norm
    # Scaling by sqrt(2) gives minimum distance 2 for unit balls and
    # multiplies the four-dimensional covolume by 4.
    squared_scale = Fraction(4, minimum_squared_norm)
    d4_covolume = d4_unscaled_covolume * squared_scale ** 2
    assert d4_covolume == 8

    # Both packings have the same unit-ball volume, so compare its coefficients.
    grid_density_coefficient = Fraction(1, grid_covolume)
    d4_density_coefficient = 1 / d4_covolume
    ratio = d4_density_coefficient / grid_density_coefficient
    assert ratio == 2
    print(f'Exact rectangular-grid optimum: {grid_density_coefficient} times the unit 4-ball volume')
    print(f'Exact feasible D4 density: {d4_density_coefficient} times the unit 4-ball volume')
    print(f'D4 density / rectangular-grid optimum = {ratio}')
    print('The certified rectangular-grid optimum is strictly below the unrestricted supremum.')


if __name__ == '__main__':
    main()
