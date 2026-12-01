from fractions import Fraction as Q


def add(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0) + v
    return {k: v for k, v in out.items() if v}


def mul(a, b):
    out = {}
    for i, u in a.items():
        for j, v in b.items():
            out[i + j] = out.get(i + j, 0) + u * v
    return {k: v for k, v in out.items() if v}


def neg(a):
    return {k: -v for k, v in a.items()}


def derivative(a):
    return {k - 1: k * v for k, v in a.items() if k}


def wedge(u, v):
    return add(mul(u[0], v[1]), neg(mul(u[1], v[0])))


one, t, tsq, zero = {0: 1}, {1: 1}, {2: 1}, {}
f = {7: 1, 0: -1}
assert add(mul(t, derivative(f)), mul({0: -7}, f)) == {0: 7}
genus = (max(f) - 1) // 2
# On the smooth projective curve y^2 = f(t), t has pole order 2 at the unique infinity P.
# Thus these polynomial pairs are sections of A plus L, with A = O(2P), L = O(4P).
a, ell = 2, 4
good = ((one, zero), (t, tsq))
bad = ((zero, one), (zero, tsq))
for basis in (good, bad):
    for section in basis:
        for poly, degree in zip(section, (a, ell)):
            assert all(2 * exponent <= degree for exponent in poly)
    support = sorted({(i, j) for u in basis for i, p in enumerate(u) for j in p})
    rows = [tuple(u[i].get(j, 0) for u in basis) for i, j in support]
    assert any(u[0] * v[1] != u[1] * v[0] for u in rows for v in rows)

assert wedge(*good) == tsq
assert good[0][0] == one and good[1][0] == t
assert not good[0][1] and good[1][1]
assert all(not u[0] for u in bad)
# The only saturated line projecting trivially to A is L. Every other line has degree at most deg(A).
# For good, the nonzero wedge bounds its space of induced sections by dimension 1 on every line.
# The projection to A is injective on good, so the induced dimension on L is zero.
# A attains the bound for the other lines. For bad, L contains both sections and attains the maximum.
wall = Q(ell - a, 2)
print(f'Same smooth curve and bundle: g={genus}, rank=2, degree={a + ell}, k=2')
print(f'Exact wall for the first section space: alpha={wall}')
for alpha in (Q(1, 2), Q(1), Q(2)):
    total = Q(a + ell, 2) + alpha
    good_max = max(Q(ell), a + alpha)
    bad_max = ell + 2 * alpha
    good_gap = good_max - total
    bad_gap = bad_max - total
    assert (good_gap < 0) == (alpha > wall)
    assert bad_gap > 0
    print(f'alpha={alpha}: max subsystem slope minus total slope: first={good_gap}, second={bad_gap}; stable={good_gap < 0},{bad_gap < 0}')
