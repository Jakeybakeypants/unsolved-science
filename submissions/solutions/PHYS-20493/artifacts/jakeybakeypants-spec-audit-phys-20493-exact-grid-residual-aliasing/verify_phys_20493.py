from fractions import Fraction as F

N = 8
h = F(1, N)
# b(t) = t^3 (1-t)^3 in the local coordinate of each cell.
coeff = [0, 0, 0, 1, -3, 3, -1]
amp = F(70, 3)


def poly(c, t):
    return sum((a * t**k for k, a in enumerate(c)), F(0))


def derivative(c):
    return [k * c[k] for k in range(1, len(c))]


d1 = derivative(coeff)
d2 = derivative(d1)
assert all(poly(c, t) == 0 for c in (coeff, d1, d2) for t in (F(0), F(1)))


def profile(cell, t, altered):
    y = h * (cell + t)
    u = y * (1 - y)
    uyy = F(-2)
    if altered:
        u += amp * poly(coeff, t)
        uyy += amp * poly(d2, t) / h**2
    return u, uyy


nodes = [(i, F(0)) for i in range(N)] + [(N - 1, F(1))]
for altered in (False, True):
    samples = [profile(i, t, altered) for i, t in nodes]
    values = [u for u, _ in samples]
    assert values[0] == values[-1] == 0
    assert all(uyy + 2 == 0 for _, uyy in samples)
    assert all((values[j - 1] - 2 * values[j] + values[j + 1]) / h**2 + 2 == 0 for j in range(1, N))
    if not altered:
        reference_values = values
    else:
        assert values == reference_values

q_ref = F(1, 2) - F(1, 3)
cell_bump_integral = sum((F(a, k + 1) for k, a in enumerate(coeff)), F(0))
q_altered = q_ref + N * h * amp * cell_bump_integral
midpoint_residual = profile(0, F(1, 2), True)[1] + 2
assert q_altered == 2 * q_ref
assert midpoint_residual == -560
print(f'{N + 1} identical nodal velocities; zero exact pointwise residual at every node')
print(f'{N - 1} identical zero centered-difference residuals; both profiles satisfy no-slip')
print(f'Exact signed momentum residual at the first cell midpoint: {midpoint_residual}')
print(f'Exact volume flux per unit span: reference={q_ref}, altered={q_altered}, ratio={q_altered / q_ref}')
