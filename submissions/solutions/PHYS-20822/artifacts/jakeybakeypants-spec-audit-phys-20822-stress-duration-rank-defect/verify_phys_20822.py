from math import log2

# Stress and exposure are normalized to 100 Pa and 10 ms.
# H is a dimensionless haemolysis fraction, not a percentage.
def haemolysis(stress, duration, alpha, beta):
    return 0.0001 * stress ** alpha * duration ** beta


def design_row(stress, duration):
    return (1.0, log2(stress), log2(duration))


def determinant(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


model_a = (2.5, 1.0)
model_b = (1.75, 0.25)
conditions = [(2.0 ** k, 2.0 ** (-k)) for k in range(-2, 3)]
rows = [design_row(s, t) for s, t in conditions]
# Columns for log stress and log duration sum to zero. The intercept
# and log stress columns are independent by the displayed minor.
assert all(row[1] + row[2] == 0.0 for row in rows)
minor = rows[0][0] * rows[1][1] - rows[0][1] * rows[1][0]
assert minor != 0.0
print(f'Coupled design: {len(rows)} distinct conditions; rank 2 of 3; nonzero minor {minor:g}')
print('Unidentifiable direction: (intercept, stress exponent, duration exponent) = (0, 1, 1)')

errors = []
for s, t in conditions:
    a = haemolysis(s, t, *model_a)
    b = haemolysis(s, t, *model_b)
    assert 0.0 < a < 1.0 and 0.0 < b < 1.0
    errors.append(abs(a - b))
assert max(errors) < 1e-15
print(f'Maximum absolute prediction difference on coupled conditions: {max(errors):.3e}')

# Keep stress fixed at 100 Pa and test a 160 ms exposure.
stress, duration = 1.0, 16.0
a = haemolysis(stress, duration, *model_a)
b = haemolysis(stress, duration, *model_b)
ratio = a / b
assert 0.0 < b < a < 1.0 and abs(ratio - 8.0) < 1e-12
print(f'Independent exposure at 100 Pa and 160 ms: H_A={a:.6g}, H_B={b:.6g}; A/B={ratio:g}')
det = determinant(rows[2], rows[3], design_row(stress, duration))
assert det == 4.0
print(f'Adding the independent exposure yields rank 3 of 3; determinant {det:g}')
