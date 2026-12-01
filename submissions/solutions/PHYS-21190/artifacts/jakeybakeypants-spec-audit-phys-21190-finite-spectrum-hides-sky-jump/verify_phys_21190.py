from fractions import Fraction as F

L = 16

# Polynomials in ascending powers of x = cos(theta).
def legendre(n):
    ps = [[F(1)], [F(0), F(1)]]
    for k in range(1, n):
        q = [F(0)] * (k + 2)
        for j, a in enumerate(ps[k]):
            q[j + 1] += F(2 * k + 1, k + 1) * a
        for j, a in enumerate(ps[k - 1]):
            q[j] -= F(k, k + 1) * a
        ps.append(q)
    return ps


def moment(a, b):
    return sum((u * v / (i + j + 1) for i, u in enumerate(a)
                for j, v in enumerate(b) if (i + j) % 2 == 0), F(0))


def step_moment(p):
    return sum((a / (i + 1) for i, a in enumerate(p) if i % 2), F(0))


ps = legendre(L + 1)
smooth = [F(0)] * (L + 1)
projection = [F(0)] * (L + 1)
weights = [(2 * l + 1) * step_moment(ps[l]) for l in range(L + 1)]
for l in range(L + 1):
    for j, a in enumerate(ps[l]):
        if l >= 2:
            smooth[j] += a / (l + 1)
        projection[j] += weights[l] * a

# Map B is map A plus sign(x) minus its finite Legendre projection.
# Both perturbations are scaled by 100 microkelvin above 2.725 K.
assert 2725000 > 100 * (sum(F(1, l + 1) for l in range(2, L + 1))
                        + 1 + sum(map(abs, weights)))
a = [moment(smooth, p) for p in ps]
b = [m + step_moment(p) - moment(projection, p) for m, p in zip(a, ps)]
assert a[:L + 1] == b[:L + 1]
assert all(m != 0 for m in a[2:L + 1])
assert a[L + 1] == 0 and b[L + 1] != 0

# For an axisymmetric map, C_l divided by 4 pi is the squared moment.
scale = 100
power_gap = max(abs((scale * u)**2 - (scale * v)**2)
                for u, v in zip(a[:L + 1], b[:L + 1]))
left = scale * (smooth[0] - projection[0] - 1)
right = scale * (smooth[0] - projection[0] + 1)
assert power_gap == 0 and right - left == 200
print(f'Max exact gap in C_l/(4 pi), l=0 through {L}: {power_gap} microkelvin squared')
print(f'Nonzero shared anisotropy powers: {L - 1}')
print(f'Equatorial jump: smooth map 0, discontinuous map {right - left} microkelvin')
print(f'At l={L + 1}, C_l/(4 pi): smooth 0, discontinuous {(scale * b[L + 1])**2} microkelvin squared')
