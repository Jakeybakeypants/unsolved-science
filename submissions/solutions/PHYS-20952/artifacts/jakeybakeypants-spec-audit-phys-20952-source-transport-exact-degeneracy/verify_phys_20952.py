from fractions import Fraction as F

# Dimensionless steady spherical diffusion outside the source.
# j = -D dn/dr, d(r^2 j)/dr = 0, n(4, E) = E^(-2).
# q = r^2 j is the source rate divided by 4 pi.
R = F(4)

def density(r, e, d, q):
    return 1 / e**2 + (q / d) * (1 / r - 1 / R)

def radial_current(r, d, q):
    gradient = -(q / d) / r**2
    return -d * gradient

energies = tuple(map(F, (1, 2, 4, 8, 16)))
radii = (F(1), F(3, 2), F(2), F(3), R)
errors = []
ratios = []
for e in energies:
    da = F(1, 10000)
    db = e * da
    qa = da / e**2
    qb = da / e
    assert qa / da == qb / db == 1 / e**2
    assert density(R, e, da, qa) == density(R, e, db, qb) == 1 / e**2
    for r in radii:
        na = density(r, e, da, qa)
        nb = density(r, e, db, qb)
        ja = radial_current(r, da, qa)
        jb = radial_current(r, db, qb)
        assert na > 0 and nb > 0 and ja > 0 and jb > 0
        assert r**2 * ja == qa and r**2 * jb == qb
        errors.append(abs(na - nb))
        ratios.append(jb / ja)
    print(f'E={e}: source rates per 4 pi = {qa} vs {qb}; ratio = {qb / qa}')

assert max(errors) == 0 and max(ratios) == 16
print(f'Exact maximum density residual over {len(errors)} radius-energy pairs: {max(errors)}')
print(f'Largest source-rate and radial-current discrepancy: {max(ratios)}x')
print('The density equality holds throughout the shell: both models have the same q/D at every energy.')
