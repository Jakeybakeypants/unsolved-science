from fractions import Fraction as F

SAMPLES = (-2, -1, 1, 2)


def scale_jet(t):
    t = F(t)
    p, d, dd = F(1, 4), F(0), F(0)
    for root in SAMPLES:
        factor = t - root
        p, d, dd = p * factor, d * factor + p, dd * factor + 2 * d
    return 1 + p**4, 4 * p**3 * d, 12 * p**2 * d**2 + 4 * p**3 * dd


def ricci_diagonal(jet):
    a, d, dd = jet
    # For the metric diag(-1, a^2, a^2, a^2) with flat spatial slices.
    spatial = a * dd + 2 * d**2
    return (-3 * dd / a, spatial, spatial, spatial)


flat_jet = (F(1), F(0), F(0))
for t in SAMPLES:
    jet = scale_jet(t)
    ricci = ricci_diagonal(jet)
    assert jet == flat_jet
    assert ricci == (0, 0, 0, 0)
    print(f'Sample t={t}: exact flat metric jet match; Ricci diagonal={tuple(map(str, ricci))}')

witness = scale_jet(0)
ricci = ricci_diagonal(witness)
assert witness == (2, 0, -10)
assert ricci == (15, -20, -20, -20)
print('Both metrics are globally Lorentzian since the scale factor is at least 1.')
print(f'Unsampled t=0: exact Ricci diagonal={tuple(map(str, ricci))}')
print('Four exact sample passes do not prove the universal vacuum equation.')
