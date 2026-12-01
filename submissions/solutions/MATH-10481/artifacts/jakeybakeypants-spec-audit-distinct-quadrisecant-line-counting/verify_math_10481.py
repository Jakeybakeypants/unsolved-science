from fractions import Fraction as Q


def horizontal_hits(vertices, y):
    hits = set()
    for (x0, y0), (x1, y1) in zip(vertices, vertices[1:] + vertices[:1]):
        if y0 == y1 == y:
            raise ValueError('Query line contains an edge')
        if y0 != y1 and min(y0, y1) <= y <= max(y0, y1):
            hits.add(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return hits


def main():
    m = 512
    a, b = Q(1, 4), Q(3, 4)
    square = [(0, 0), (1, 0), (1, 1), (0, 1)]
    edges = list(zip(square, square[1:] + square[:1]))
    supporting_lines = {('y', p[1]) if p[1] == q[1] else ('x', p[0]) for p, q in edges}
    assert len(supporting_lines) == 4
    witnesses = {((0, 1), (a, 1), (Q(1, 2), 1), (b + Q(j, 4 * (m + 1)), 1)) for j in range(1, m + 1)}
    assert len(witnesses) == m
    assert all(len(set(w)) == 4 and all(0 <= x <= 1 and y == 1 for x, y in w) for w in witnesses)
    print(f'Square boundary: {len(witnesses)} distinct exact four-point records on one line; only {len(supporting_lines)} quadrisecant lines under the at-least-four-points convention.')
    print('Any other in-plane line meets the square boundary in at most two points; any noncoplanar line meets its plane in at most one point.')
    for k in (4, 12, 24):
        eps = Q(1, 2**k)
        notch = [(Q(0), Q(0)), (Q(1), Q(0)), (Q(1), Q(1)), (b, Q(1)), (b, 1 - eps), (a, 1 - eps), (a, Q(1)), (Q(0), Q(1))]
        levels = {1 - eps * Q(j, m + 1) for j in range(1, m + 1)}
        assert len(levels) == m
        for y in levels:
            assert 1 - eps < y < 1
            assert horizontal_hits(notch, y) == {Q(0), a, b, Q(1)}
        gap = max(1 - y for y in levels)
        assert gap == eps * Q(m, m + 1)
        print(f'Notch depth {eps}: {len(levels)} distinct lines with exactly four isolated crossings; max offset from y=1 is {gap}.')
    print('For every 0 < t < 1, the line y=1-eps*t has the same four crossing abscissae. The entire family collapses to y=1 as eps tends to zero.')


if __name__ == '__main__':
    main()
