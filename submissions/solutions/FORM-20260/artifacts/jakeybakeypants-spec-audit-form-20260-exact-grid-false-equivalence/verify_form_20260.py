from fractions import Fraction as F
from itertools import product


def interpolate(x, knots):
    for (a, b), (c, d) in zip(knots, knots[1:]):
        if a <= x <= c:
            return b + (x - a) * (d - b) / (c - a)
    raise ValueError('Input outside the unit interval')


def main():
    n = 20
    knots = [(F(0), F(0)), (F(19, 20), F(19, 20)),
             (F(39, 40), F(79, 80)), (F(1), F(1))]
    inverse_knots = [(y, x) for x, y in knots]
    assert all(a < c and b < d for (a, b), (c, d) in zip(knots, knots[1:]))

    def candidate(x, y):
        return interpolate(interpolate(x, knots) * interpolate(y, knots), inverse_knots)

    grid = [F(i, n) for i in range(n + 1)]
    matches = sum(candidate(x, y) == x * y for x, y in product(grid, repeat=2))
    assert matches == len(grid) ** 2 == 441
    x, y = F(1, 2), F(39, 40)
    expected = x * y
    observed = candidate(x, y)
    assert observed - expected == F(1, 160)
    print(f'Exact grid matches: {matches}/{len(grid) ** 2}')
    print(f'Exact off-grid witness ({x}, {y}): product={expected}, candidate={observed}, difference={observed - expected}')
    print('Exhaustive agreement on the rational grid does not certify equality on the unit square.')


if __name__ == '__main__':
    main()
