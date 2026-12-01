from fractions import Fraction as F


def scattering_matrix(a, b):
    assert a * a + b * b == 1
    v = (F(1), 2 * a, 2 * b)
    norm_sq = sum(x * x for x in v)
    return tuple(tuple(F(i == j) - 2 * v[i] * v[j] / norm_sq
                       for j in range(3)) for i in range(3))


def check_constraints(s):
    for i in range(3):
        for j in range(3):
            assert s[i][j] == s[j][i]
            assert sum(s[k][i] * s[k][j] for k in range(3)) == F(i == j)


def entrance_observables(s):
    p1, p2 = (s[j][0] ** 2 for j in (1, 2))
    return s[0][0], (1 - s[0][0]) ** 2, p1 + p2


a = scattering_matrix(F(3, 5), F(4, 5))
b = scattering_matrix(F(5, 13), F(12, 13))
for s in (a, b):
    check_constraints(s)
    assert all(s[j][0] != 0 for j in (1, 2))

# This is an illustrative exact benchmark, not a call to a deployed verifier.
target = (F(3, 5), F(4, 25), F(16, 25))
assert entrance_observables(a) == entrance_observables(b) == target
pa, pb = a[1][0] ** 2, b[1][0] ** 2
assert pa == F(144, 625) and pb == F(16, 169)
assert pa > 2 * pb
assert pa != b[2][0] ** 2
print('Both matrices satisfy exact symmetry and unitarity.')
print('Both pass the same exact checks: elastic S00, reduced elastic strength, inclusive reaction probability =', tuple(map(str, target)))
print(f'Fixed exit 1 probability: {pa} versus {pb}; exact gap = {pa - pb}; ratio = {pa / pb}')
print(f'Fixed exit 1 branching fraction: {pa / target[2]} versus {pb / target[2]}')
