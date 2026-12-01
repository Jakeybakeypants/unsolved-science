from fractions import Fraction

N = 1000
TOL = 1
CUTOFF = Fraction(99, 100)
# Reference: the 3D segment from (0, 0, 0) to (N, 0, 0).
sparse = [(0, 0, 0), (N, 0, 0), (N, N, 0)]
dense = [(x, 0, 0) for x in range(N + 1)] + [(N, N, 0)]


def vertex_score(points):
    assert all(0 <= x <= N and y >= 0 and z == 0 for x, y, z in points)
    return Fraction(sum(y <= TOL for x, y, z in points), len(points))


def length_score(points):
    matched = total = 0
    for (x, y, z), (u, v, w) in zip(points, points[1:]):
        assert z == w == 0 and 0 <= x <= u <= N and 0 <= y <= v
        assert (x == u) != (y == v)
        length = u - x + v - y
        total += length
        if y == v:
            matched += length if y <= TOL else 0
        else:
            matched += max(0, min(v, TOL) - y)
    return Fraction(matched, total)


assert dense[0] == sparse[0] and dense[-2:] == sparse[1:]
assert all(p == (i, 0, 0) for i, p in enumerate(dense[:-1]))
assert vertex_score(sparse) == Fraction(2, 3)
assert vertex_score(dense) == Fraction(1001, 1002)
assert length_score(sparse) == length_score(dense) == Fraction(1001, 2000)
assert vertex_score(sparse) < CUTOFF < vertex_score(dense)
assert length_score(dense) < CUTOFF
print('Same oriented 3D polyline; only the correct leg was subdivided.')
print(f'Illustrative exact cutoff: {CUTOFF}')
for name, points in [('sparse', sparse), ('densified', dense)]:
    score = vertex_score(points)
    print(f'{name}: {len(points)} vertices, vertex score {score}, passes: {score >= CUTOFF}')
    print(f'{name}: in-tolerance arc-length fraction {length_score(points)}')
print(f'Out-of-tolerance arc-length fraction in both encodings: {1 - length_score(dense)}')
