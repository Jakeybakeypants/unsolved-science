from fractions import Fraction as Q
from itertools import combinations
from math import prod


def main():
    roots = [Q(i, 16) for i in range(17)]
    grid = [r * r for r in roots]
    positive = grid[1:]

    def polynomial(t):
        return prod(s - t for s in positive)

    def good(r):
        return r * r, Q(0)

    def bad(r):
        t = r * r
        return t, r * polynomial(t) ** 2

    def in_set(point):
        x, y = point
        return 0 < x <= 1 and y >= 0 and y * y <= x

    def squared_distance(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))

    assert good(Q(0)) == bad(Q(0)) == (0, 0)
    assert all(good(r) == bad(r) for r in roots)
    assert all(in_set(bad(r)) for r in roots[1:])
    pairs = list(combinations(roots, 2))
    assert all(squared_distance(bad(a), bad(b)) == (a * a - b * b) ** 2 for a, b in pairs)
    print(f'Identical exact values at {len(roots)} parameters; all {len(pairs)} pairwise 1-Lipschitz checks pass.')

    p0 = polynomial(Q(0))
    assert p0 > 0
    for bound in (1, 100, 1000000):
        r = min(p0 ** 2 / (4 * bound), min(positive) / (4 * len(positive)))
        t, y = bad(r)
        assert 0 < t < min(positive) and in_set((t, y))
        ratio = y / t
        assert ratio > 2 * bound
        assert squared_distance(bad(r), bad(Q(0))) > (bound * t) ** 2
        print(f'Off-grid exact witness: vertical displacement divided by parameter gap exceeds {2 * bound}; L={bound} fails.')

    print('For all 0 < t <= 1, each factor has magnitude at most 1, so the bad curve stays in the set.')
    print('Its vertical displacement divided by t is p(t)^2 / sqrt(t); p(0) > 0 proves no finite Lipschitz constant exists.')


if __name__ == '__main__':
    main()
