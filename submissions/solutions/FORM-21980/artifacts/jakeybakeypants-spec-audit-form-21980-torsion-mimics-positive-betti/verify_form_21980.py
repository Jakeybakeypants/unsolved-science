from math import gcd


def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2))
                       for j in range(2)) for i in range(2))


def invariants(a):
    det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
    assert det != 0
    d1 = gcd(*(x for row in a for x in row))
    return det, (d1, abs(det) // d1)


a = ((2, 1), (1, 1))
identity = ((1, 0), (0, 1))

# The figure-eight knot exterior fibers over the circle with punctured
# torus fiber and homological monodromy A. The preferred longitude is
# the fiber boundary; the meridian projects to a base generator.
# The degree-five cyclic cover of the exterior has monodromy A^5.
# The 5/1 filling slope lies in its peripheral subgroup and is primitive
# upstairs, with coordinates (1, 1) in the lifted peripheral basis
# (meridian^5, longitude). Filling extends the connected unbranched cover.
# In each mapping torus, the filling kills the free base generator:
# the longitude is zero in H_1, and the meridian upstairs is meridian^5.
# Hence the two filled H_1 groups are cokernels of A^n - I.

power = identity
for n in range(1, 6):
    power = mul(power, a)
    if n not in (1, 5):
        continue
    rel = tuple(tuple(power[i][j] - identity[i][j] for j in range(2))
                for i in range(2))
    det, smith = invariants(rel)
    if n == 1:
        assert smith == (1, 1)
        print('Exterior abelianization check: coker(A-I) is trivial; H_1 has only the free base generator.')
    else:
        assert rel == ((88, 55), (55, 33))
        assert det == -121 and smith == (11, 11)
        assert all(x % 11 == 0 for row in rel for x in row)
        rank_q = 2
        rank_f11 = 0
        b1_q = 2 - rank_q
        dim_f11 = 2 - rank_f11
        print(f'Connected degree-{n} cover of figure-eight 5/1 filling:')
        print(f'  Relations: {rel}; determinant: {det}; Smith factors: {smith}')
        print(f'  dim H_1 over F_11 = {dim_f11}; b_1 over Q = {b1_q}')
        print(f'  Positive-dimension test: F_11={dim_f11 > 0}; Q={b1_q > 0}')
        assert dim_f11 > 0 and b1_q == 0
