from fractions import Fraction as F


def certificate(r):
    # Equatorial timelike Schwarzschild motion in units G = c = M = 1.
    # The proper-time radial equation is r_dot squared + V = E squared.
    l2 = F(16)
    v = (1 - 2 / r) * (1 + l2 / r**2)
    dv = 2 / r**2 - 2 * l2 / r**3 + 6 * l2 / r**4
    d2v = -4 / r**3 + 6 * l2 / r**4 - 24 * l2 / r**5
    e2 = v
    residuals = (e2 - v, dv)
    assert r > 2 and e2 > 0
    assert r**4 * dv == 2 * (r - 4) * (r - 12)
    assert residuals == (0, 0)
    # Linearized proper-time radial motion has omega squared = V'' / 2.
    omega2 = d2v / 2
    label = 'stable' if omega2 > 0 else 'unstable'
    print(f'r={r}, L squared={l2}, E squared={e2}, exact residuals={residuals}, omega squared={omega2}: {label}')
    return residuals, omega2


inner = certificate(F(4))
outer = certificate(F(12))
assert inner[0] == outer[0]
assert inner[1] == F(-1, 32) and outer[1] == F(1, 2592)
print('At identical mass and angular momentum, the same zero-residual check admits opposite radial stability verdicts.')
print('This demonstrates ambiguity in the written criterion, not acceptance by a live verifier.')