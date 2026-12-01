from fractions import Fraction as F
from math import isqrt


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def norm_sq(v):
    # Coordinates in the basis (1, 0), (0, sqrt(3)).
    return v[0] ** 2 + 3 * v[1] ** 2


def check(points):
    center = tuple(F(sum(p[k] for p in points), 3) for k in range(2))
    distances = []
    accelerations = []
    for i, p in enumerate(points):
        a = [F(0), F(0)]
        for j, q in enumerate(points):
            if i == j:
                continue
            v = sub(q, p)
            d2 = norm_sq(v)
            d = isqrt(d2)
            assert d > 0 and d * d == d2
            if i < j:
                distances.append(d2)
            for k in range(2):
                a[k] += F(v[k], d ** 3)
        accelerations.append(a)
    offsets = [sub(p, center) for p in points]
    lam = next(-a[k] / r[k] for a, r in zip(accelerations, offsets)
               for k in range(2) if r[k])
    residual = max(abs(a[k] + lam * r[k])
                   for a, r in zip(accelerations, offsets) for k in range(2))
    assert lam > 0 and residual == 0
    key = tuple(F(d2, sum(distances)) for d2 in distances)
    u, v = sub(points[1], points[0]), sub(points[2], points[0])
    area = u[0] * v[1] - u[1] * v[0]
    return key, (area > 0) - (area < 0), residual


# Completeness for three labeled unit masses:
# At a noncollinear vertex the two edge vectors are independent.
# Comparing their coefficients in the force equation gives equal incident
# distances. Applying this at two vertices forces an equilateral triangle.
# For a collinear triple put the endpoints at 0 and 1 and the middle at t.
# The middle acceleration is 1/(1-t)^2 - 1/t^2, with sign(t-1/2).
# Its required central acceleration has sign(1/2-t), since the center
# is (1+t)/3 and lambda is positive. Hence t = 1/2.

cases = [((0, 0), (2, 0), (1, s)) for s in (1, -1)]
for middle in range(3):
    xs = [0] * 3
    xs[middle] = 1
    xs[next(i for i in range(3) if i != middle)] = 2
    cases.append(tuple((x, 0) for x in xs))

rows = [check(points) for points in cases]
unsigned_count = len({key for key, _, _ in rows})
signed_count = len({(key, sign) for key, sign, _ in rows})
assert rows[0][0] == rows[1][0] and rows[0][1] == -rows[1][1] != 0
assert (signed_count, unsigned_count) == (5, 4)
print('Maximum exact force residual:', max(r for _, _, r in rows))
print('Equilateral normalized labeled distances:', tuple(map(str, rows[0][0])))
print('Equilateral orientation signs:', rows[0][1], rows[1][1])
print('Count modulo translations, positive scaling, and rotations:', signed_count)
print('Count when reflections are also identified:', unsigned_count)
