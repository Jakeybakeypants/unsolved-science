from collections import defaultdict
from itertools import product
from math import gcd

N = 8
BITS = (0, 1)


def shear(p):
    x, y, z = p
    return x, y + x % 2, z


def plane(face):
    a, b, c, _ = face
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    normal = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    d = gcd(*normal)
    assert d > 0
    if next(t for t in normal if t) < 0:
        d = -d
    normal = tuple(t // d for t in normal)
    offset = sum(t * q for t, q in zip(normal, a))
    assert all(sum(t * q for t, q in zip(normal, p)) == offset for p in face)
    return normal + (offset,)


patches = defaultdict(list)
for y, z in product(BITS, repeat=2):
    if y == z:
        x = N * y
        patches[0, y].append(((x, 0, 0), (x, 1, 0), (x, 1, 1), (x, 0, 1)))
    for x in range(N):
        if z == 0:
            patches[1, y].append(((x, y, 0), (x + 1, y, 0), (x + 1, y, 1), (x, y, 1)))
        if y == 0:
            patches[2, z].append(((x, 0, z), (x + 1, 0, z), (x + 1, 1, z), (x, 1, z)))

planes = set()
edge_owners = defaultdict(list)
for label, faces in patches.items():
    for face in faces:
        q = tuple(map(shear, face))
        planes.add(plane(q))
        for a, b in zip(q, q[1:] + q[:1]):
            edge_owners[tuple(sorted((a, b)))].append(label)
assert all(len(owners) == 2 for owners in edge_owners.values())

interfaces = defaultdict(set)
for edge, owners in edge_owners.items():
    if owners[0] != owners[1]:
        interfaces[tuple(sorted(owners))].add(edge)

# Each pair of box sides on different axes shares one full edge chain.
lengths = (N, 1, 1)
expected = {}
for a in range(3):
    for b in range(a + 1, 3):
        free = 3 - a - b
        for sa, sb in product(BITS, repeat=2):
            p = [0, 0, 0]
            p[a], p[b] = sa * lengths[a], sb * lengths[b]
            chain = []
            for k in range(lengths[free] + 1):
                p[free] = k
                chain.append(shear(p))
            expected[((a, sa), (b, sb))] = {
                tuple(sorted((u, v))) for u, v in zip(chain, chain[1:])
            }
assert dict(interfaces) == expected
assert len(interfaces) == 12 and len(patches) == 6

# The lower boundary at x = 1 has y = 1, so the midpoint is outside.
a, b = shear((0, 0, 0)), shear((2, 0, 0))
mid = tuple((u + v) // 2 for u, v in zip(a, b))
assert mid == (1, 0, 0) and mid[1] < mid[0] % 2

facet_limit = 14  # Fedorov's classification in dimension three.
assert len(planes) == 20 > facet_limit
print('Nonconvexity witness:', a, b, 'have exterior midpoint', mid)
print('Folded convention: 6 disk patches and 12 cube edge chains; valid cube structure.')
print(f'Planar convention: at least {len(planes)} patches, versus at most {facet_limit} parallelohedron facets; impossible.')
print('The results concern the same exact translational tile, not a universal proof or a live adapter verdict.')
