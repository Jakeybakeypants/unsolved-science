from fractions import Fraction
from itertools import product

# X is a product of sphere pairs. L is the product of their anti-diagonals.
# Each map rotates the two spheres about the vertical axis.
I = ((1, 0), (0, 1))
R = ((0, -1), (1, 0))
S = ((-1, 0), (0, -1))


def difference(a, b):
    return tuple(tuple(a[i][j] - b[i][j] for j in range(2)) for i in range(2))


def det(a):
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


def rotate(a, p):
    x, y, z = p
    return (a[0][0] * x + a[0][1] * y, a[1][0] * x + a[1][1] * y, z)


def neg(p):
    return tuple(-x for x in p)


poles = ((0, 0, 1), (0, 0, -1))
k = 5

# An invertible I-A forces the horizontal coordinates of any fixed point to be zero.
assert det(difference(I, R)) == 2
assert det(difference(I, S)) == 4
for label, b in [('different rotations', S), ('equal rotations', R)]:
    ambient_jacobian_det = (det(difference(I, R)) * det(difference(I, b))) ** k
    fixed = set(product(tuple(product(poles, repeat=2)), repeat=k))
    assert all(all(rotate(R, p) == p and rotate(b, q) == q for p, q in pt) for pt in fixed)
    assert ambient_jacobian_det != 0 and len(fixed) == 1024
    print(f'{label}: {len(fixed)} ambient fixed points, all nondegenerate; det(I-Dphi) = {ambient_jacobian_det}')

    # A point (R*p, -b*p) of phi(L) lies in L iff (R-b) annihilates the horizontal part of p.
    relative_det = det(difference(R, b))
    if relative_det:
        real_intersections = {pt for pt in fixed if all(q == neg(p) for p, q in pt)}
        assert len(real_intersections) == 32
        print(f'  L versus phi(L): exactly {len(real_intersections)} transverse points; per-pair tangent test det(R-b) = {relative_det}')
        print(f'  Ambient count overstates the intersection count by a factor of {len(fixed) // len(real_intersections)}')
    else:
        assert b == R
        # Equal rotations commute with the antipodal map, so phi(L) = L exactly.
        samples = set()
        for t in range(1025):
            p = (Fraction(1 - t*t, 1 + t*t), Fraction(2*t, 1 + t*t), 0)
            assert sum(x*x for x in p) == 1
            q = rotate(R, p)
            assert rotate(b, neg(p)) == neg(q)
            samples.add((q, neg(q)))
        assert len(samples) == 1025
        print(f'  L versus phi(L): the entire {2*k}-dimensional L, with no transverse points; {len(samples)} distinct exact witnesses in one sphere pair alone')
