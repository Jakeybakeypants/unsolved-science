from fractions import Fraction as F
from math import prod


def anomaly_checks(n):
    # Left-handed Weyl multiplets: color dimension, weak dimension, 6Y.
    fields = ((3, 2, 1), (3, 1, -4), (3, 1, 2), (1, 2, -3), (1, 1, 6))
    # Mixed nonabelian coefficients omit a common fundamental index.
    su3_cubic = n * (2 - 1 - 1)
    su3_mixed = n * sum(w * q for c, w, q in fields if c == 3)
    su2_mixed = n * sum(c * q for c, w, q in fields if w == 2)
    grav_mixed = n * sum(c * w * q for c, w, q in fields)
    y_cubic = n * sum(c * w * q**3 for c, w, q in fields)
    witten = (n * sum(c for c, w, q in fields if w == 2)) % 2
    return su3_cubic, su3_mixed, su2_mixed, grav_mixed, y_cubic, witten


def fit(targets):
    x, y, z = map(F, targets)
    c = (z - 2 * y + x) / 2
    b = y - x - 3 * c
    return x - b - c, b, c


def value(coeffs, g):
    return sum(coef * g**power for power, coef in enumerate(coeffs))


def extend(coeffs, fourth):
    # Add k*(g-1)*(g-2)*(g-3), which leaves all three fitted values fixed.
    k = (F(fourth) - value(coeffs, 4)) / 6
    a, b, c = coeffs
    return a - 6*k, b + 11*k, c - 6*k, k


for n in (1, 2, 3, 4, 8):
    checks = anomaly_checks(n)
    assert checks == (0,) * 6
    print(f'N={n}: anomaly coefficients and Witten parity = {checks}')

# Illustrative positive rational Yukawa eigenvalues, not experimental data.
targets = (
    (F(1, 10000), F(1, 100), F(9, 10)),
    (F(1, 20000), F(1, 1000), F(1, 40)),
    (F(1, 300000), F(1, 1500), F(1, 100)),
)
residuals = []
for row in targets:
    coeffs = fit(row)
    residuals.extend(abs(value(coeffs, g) - row[g-1]) for g in (1, 2, 3))
    extensions = [extend(coeffs, fourth) for fourth in (F(1, 3), F(2, 3))]
    for extended, fourth in zip(extensions, (F(1, 3), F(2, 3))):
        assert tuple(value(extended, g) for g in (1, 2, 3, 4)) == row + (fourth,)
assert max(residuals) == 0
# Three independent Vandermonde blocks map the nine coefficients to nine targets.
block_det = prod(j-i for i in (1, 2, 3) for j in (1, 2, 3) if j > i)
det = block_det**len(targets)
assert det == 8
print(f'Exact residual across nine fitted targets: {max(residuals)}')
print(f'Coefficient-to-target determinant: {det}; rank 9 of 9; no parameter-free relation among these targets')
print('Each sector admits fourth Yukawa values 1/3 and 2/3 with identical first-three values')
