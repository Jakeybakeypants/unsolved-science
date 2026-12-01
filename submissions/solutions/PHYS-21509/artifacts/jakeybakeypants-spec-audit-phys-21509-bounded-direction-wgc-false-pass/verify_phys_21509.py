from fractions import Fraction as F
from math import lcm


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def rectangle(v, w, a, b):
    return [tuple(s * a * x + t * b * y for x, y in zip(v, w))
            for s in (-1, 1) for t in (-1, 1)]


def spectrum(vertices):
    states = []
    for z in vertices:
        mass = lcm(*(x.denominator for x in z))
        q = tuple(x * mass for x in z)
        assert mass > 0 and all(x.denominator == 1 for x in q)
        states.append((tuple(int(x) for x in q), mass))
    return states


def support(states, n):
    return max(F(dot(q, n), mass) for q, mass in states)


def main():
    bound = 32
    m = bound + 2
    c = m * m + 1
    hidden = (m * m - 1, 2 * m)
    v = tuple(F(x, c) for x in hidden)
    w = (-v[1], v[0])
    assert dot(v, v) == dot(w, w) == 1 and dot(v, w) == 0
    a = 1 - F(1, 4 * bound * c)
    base = rectangle(v, w, a, 2)
    square = rectangle(v, w, 1, 1)
    bad = spectrum(base)
    good = spectrum(base + square)

    checked = 0
    for x in range(-bound, bound + 1):
        for y in range(-bound, bound + 1):
            if x == y == 0:
                continue
            n = (x, y)
            h = support(bad, n)
            assert h == support(good, n)
            assert h > 0 and h * h >= dot(n, n)
            checked += 1

    assert max(map(abs, hidden)) > bound
    assert dot(hidden, hidden) == c * c
    bad_ratio = support(bad, hidden) / c
    good_ratio = support(good, hidden) / c
    assert bad_ratio == a < 1 == good_ratio
    # The good hull contains the square in the orthonormal basis (v, w).
    # The square contains the entire unit disk, not just the tested probes.
    good_points = {tuple(F(x, mass) for x in q) for q, mass in good}
    assert all(z in good_points for z in square)
    print(f'{checked} exact integer-direction probes: identical support values; both spectra pass all probes')
    print(f'Missed direction {hidden}: bad support / extremal support = {bad_ratio}; good = {good_ratio}')
    print(f'Exact support deficit in the bad spectrum: {1 - bad_ratio}')
    print('Global verdict: the bad hull excludes v; the good hull contains the unit disk')


if __name__ == '__main__':
    main()
