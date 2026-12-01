from fractions import Fraction
from math import isqrt

# Gaussian integers are stored as pairs. All checks use exact arithmetic.
def mul(a, b):
    return (a[0]*b[0] - a[1]*b[1], a[0]*b[1] + a[1]*b[0])


def conj(a):
    return (a[0], -a[1])


def norm2(a):
    return a[0]**2 + a[1]**2


def total(values):
    x, y = 0, 0
    for a, b in values:
        x, y = x + a, y + b
    return (x, y)


def matmul(a, b):
    return [[total(mul(a[i][k], b[k][j]) for k in range(3))
             for j in range(3)] for i in range(3)]


def real_matrix(a):
    return [[(x, 0) for x in row] for row in a]


# U = R23 U13 R12 with a nonzero CP invariant.
r12 = real_matrix([[4, 3, 0], [-3, 4, 0], [0, 0, 5]])
r13 = [[(1591, 0), (0, 0), (0, -240)],
       [(0, 0), (1609, 0), (0, 0)],
       [(0, -240), (0, 0), (1591, 0)]]
r23 = real_matrix([[29, 0, 0], [0, 21, 20], [0, -20, 21]])
D = 5 * 1609 * 29
u = matmul(matmul(r23, r13), r12)
v = [[conj(row[j]) for j in (1, 0, 2)] for row in u]
m, n = (0, 1, 33), (32, 33, 0)
for w in (u, v):
    for i in range(3):
        for j in range(3):
            assert total(mul(w[i][k], conj(w[j][k])) for k in range(3)) == (D**2 * int(i == j), 0)
assert m[1] - m[0] == n[1] - n[0] == 1
assert m[2] - m[0] > 0 > n[2] - n[0]
assert norm2(u[0][0]) > norm2(u[0][1])
assert norm2(v[0][0]) < norm2(v[0][1])
j_num = mul(mul(u[0][0], u[1][1]), conj(mul(u[0][1], u[1][0])))[1]
assert j_num != 0


def amplitude(w, spectrum, powers, d, alpha, beta, anti):
    terms = []
    for k, exponent in enumerate(spectrum):
        coefficient = mul(w[beta][k], conj(w[alpha][k]))
        if anti:
            coefficient = conj(coefficient)
        x, y = mul(coefficient, powers[exponent])
        scale = d**(33 - exponent)
        terms.append((x*scale, y*scale))
    return total(terms)


checks = 0
largest = Fraction(0)
example = None
for phase in ((0, 1), (3, 4), (5, 12), (8, 15)):
    d = isqrt(norm2(phase))
    assert d*d == norm2(phase)
    powers = [(1, 0)]
    for k in range(33):
        powers.append(mul(powers[-1], phase))
    denom = D**4 * d**66
    for anti in (False, True):
        for alpha in range(3):
            row_sum = 0
            for beta in range(3):
                a = norm2(amplitude(u, m, powers, d, alpha, beta, anti))
                b = norm2(amplitude(v, n, powers, d, alpha, beta, anti))
                assert a == b
                row_sum += a
                largest = max(largest, Fraction(abs(a - b), denom))
                checks += 1
                if phase == (0, 1) and not anti and (alpha, beta) == (0, 1):
                    example = Fraction(a, denom)
            assert row_sum == denom
assert checks == 72 and largest == 0
assert example is not None and 0 < example < 1
print('Delta m21 squared in both models:', m[1] - m[0])
print('Delta m31 squared in models A and B:', m[2] - m[0], n[2] - n[0])
print('Solar mixing sin squared in A and B:', Fraction(9, 25), Fraction(16, 25))
print('Model A Jarlskog invariant:', Fraction(j_num, D**4))
print('Shared nontrivial electron-to-muon appearance probability:', example)
print('Exact channel comparisons:', checks, '| maximum probability difference:', largest)
