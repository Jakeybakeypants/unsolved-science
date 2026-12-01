from fractions import Fraction
from itertools import product
from math import prod


def delta_schur_coefficients(q, t):
    # For n=2 and k=1, the modified Macdonald basis has Schur
    # coordinates (1, q) and (1, t). The Delta_e1 eigenvalues
    # are 1+q and 1+t. Apply the operator to e2 = s_(1,1).
    # Cancel q-t symbolically before evaluating diagonal points.
    if q == t:
        return 1, 1 + 2 * q
    scale = Fraction(1, q - t)
    return scale * ((1 + q) - (1 + t)), scale * (q * (1 + q) - t * (1 + t))


def candidate_schur_coefficients(q, t, grid):
    s2, s11 = delta_schur_coefficients(q, t)
    perturbation = prod((q - a) * (t - a) for a in grid) ** 2
    return s2, s11 + perturbation


def main():
    grid = (0, 1, 2)
    points = tuple(product(grid, repeat=2))
    matches = sum(delta_schur_coefficients(q, t) == candidate_schur_coefficients(q, t, grid) for q, t in points)
    assert matches == len(points)
    q, t = 3, 4
    expected = delta_schur_coefficients(q, t)
    candidate = candidate_schur_coefficients(q, t, grid)
    assert expected == (1, 8)
    assert candidate == (1, 20744)
    print(f'Exact Schur-vector matches on public grid: {matches}/{len(points)}')
    print('Schur basis order: s_(2), s_(1,1)')
    print(f'At q={q}, t={t}, expected {tuple(map(int, expected))}, candidate {tuple(map(int, candidate))}')
    print(f'Exact coefficient error: {int(candidate[1] - expected[1])}')


if __name__ == '__main__':
    main()
