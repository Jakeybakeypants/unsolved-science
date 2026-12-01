from fractions import Fraction
from itertools import product


def zero_map(x):
    return Fraction(0)


def tent_map(x):
    return 66 * max(Fraction(0), 1 - abs(x - 33))


def inequality_sides(mapping, x, y):
    tx, ty = mapping(x), mapping(y)
    return 2 * (tx - ty) ** 2, (tx - y) ** 2 + (ty - x) ** 2


def main():
    # Use exact rationals for a finite test on the real Hilbert line.
    samples = [Fraction(k, 2) for k in range(-64, 65)]
    checked = 0
    for x, y in product(samples, repeat=2):
        baseline = inequality_sides(zero_map, x, y)
        candidate = inequality_sides(tent_map, x, y)
        assert candidate == baseline
        assert candidate[0] <= candidate[1]
        checked += 1
    print(f'Identical passing exact checks: {checked} ordered pairs')

    x, y = Fraction(33), Fraction(0)
    lhs, rhs = inequality_sides(tent_map, x, y)
    assert (lhs, rhs) == (8712, 5445)
    print(f'Exact violation at ({x}, {y}): {lhs} > {rhs}, gap {lhs - rhs}')


if __name__ == '__main__':
    main()
