from fractions import Fraction
from itertools import combinations_with_replacement


def zero(x):
    return Fraction(0)


def midpoint_gap(function, a, b):
    return function((a + b) / 2) - (function(a) + function(b)) / 2


def main():
    grid = [Fraction(i, 64) for i in range(65)]
    pairs = list(combinations_with_replacement(grid, 2))
    probes = set(grid) | {(a + b) / 2 for a, b in pairs}
    left, right = sorted(probes)[:2]
    peak = (left + right) / 2

    def tent(x):
        return max(Fraction(0), 1 - abs(x - peak) / (peak - left))

    assert all(tent(x) == zero(x) for x in probes)
    zero_gaps = [midpoint_gap(zero, a, b) for a, b in pairs]
    tent_gaps = [midpoint_gap(tent, a, b) for a, b in pairs]
    assert zero_gaps == tent_gaps == [0] * len(pairs)
    witness_gap = midpoint_gap(tent, left, right)
    assert midpoint_gap(zero, left, right) == 0
    assert witness_gap == 1

    print(f'Identical exact values at all {len(probes)} queried inputs')
    print(f'Both functions pass all {len(pairs)} exact grid-pair midpoint checks')
    print(f'At endpoints {left} and {right}, midpoint {peak}, the tent violates convexity by {witness_gap}')


if __name__ == '__main__':
    main()
