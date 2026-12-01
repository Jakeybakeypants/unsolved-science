from collections import Counter


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def det(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


equator = ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))
valid = equator + ((0, 0, 1), (3, 0, -4))
folded = equator + ((0, 0, 1), (3, 0, 4))
faces = tuple((4, i, (i + 1) % 4) for i in range(4)) + tuple(
    (5, (i + 1) % 4, i) for i in range(4)
)


def triangles(vertices):
    return tuple(tuple(vertices[i] for i in face) for face in faces)


def gram(t):
    return tuple(dot(a, b) for a in t for b in t)


def multiplicity(ts, p):
    count = 0
    for a, b, c in ts:
        d = det(a, b, c)
        count += all(d * n > 0 for n in (
            det(p, b, c), det(a, p, c), det(a, b, p)))
    return count


a = triangles(valid)
b = triangles(folded)
assert tuple(map(gram, a)) == tuple(map(gram, b))
for vertices, ts in ((valid, a), (folded, b)):
    assert len(vertices) == len(set(vertices)) == 6
    assert len(set(map(frozenset, ts))) == len(ts) == 8
    assert all(det(*t) for t in ts)

edges = Counter()
for i, j, k in faces:
    for u, v in ((i, j), (j, k), (k, i)):
        edges[tuple(sorted((u, v)))] += 1
assert len(edges) == 12 and set(edges.values()) == {2}
assert 6 - len(edges) + len(faces) == 2

# A face is the radial projection of the positive cone of its three rays.
# For a fan center c and a point p on the same side of the equator,
# subtract (p_z / c_z) times c from p. The residual is equatorial.
# The four consecutive equator pairs span the four quadrants, so the
# residual belongs to one sector except on boundaries. Thus each fan
# partitions its hemisphere and has exact unsigned area 2*pi.
assert tuple(det((0, 0, 1), equator[i], equator[(i + 1) % 4])
             for i in range(4)) == (1, 1, 1, 1)
assert valid[4][2] > 0 > valid[5][2]
assert folded[4][2] > 0 and folded[5][2] > 0

north = (1, 1, 1)
south = (1, 1, -1)
ma = (multiplicity(a, north), multiplicity(a, south))
mb = (multiplicity(b, north), multiplicity(b, south))
assert ma == (1, 1) and mb == (2, 0)
assert sum(det(*t) > 0 for t in a) == 8
assert sum(det(*t) > 0 for t in b) == 4
print('Both candidates: 6 distinct vertices, 8 distinct faces, 12 twice-used edges, Euler characteristic 2.')
print('All 8 corresponding face Gram matrices agree exactly; both unsigned face-area sums are 4*pi.')
print('Valid: union area 4*pi; north/south interior multiplicities', ma)
print('Folded: union area 2*pi; north/south interior multiplicities', mb)
print('Outward-oriented faces: valid 8/8, folded 4/8.')
