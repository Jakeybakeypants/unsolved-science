from fractions import Fraction as F

GAMMA = F(7, 5)
M1_SQ = F(9)
TURN_TAN = F(1, 4)


def residual(t):
    # Denominator-cleared oblique-shock turning relation, t = tan(beta).
    return TURN_TAN * t * ((M1_SQ * (GAMMA + 1) + 2)
                           + (M1_SQ * (GAMMA - 1) + 2) * t*t) - 2 * ((M1_SQ - 1) * t*t - 1)


def normal_mach_sq(t):
    return M1_SQ * t*t / (1 + t*t)


def pressure_ratio(x):
    return 1 + 2 * GAMMA * (x - 1) / (GAMMA + 1)


def density_ratio(x):
    return (GAMMA + 1) * x / ((GAMMA - 1) * x + 2)


def certificate(label, a, b):
    fa, fb = residual(a), residual(b)
    # The denominator is positive. Opposite exact signs certify an exact root.
    assert TURN_TAN < a < b and fa * fb < 0
    xlo, xhi = normal_mach_sq(a), normal_mach_sq(b)
    plo, phi = pressure_ratio(xlo), pressure_ratio(xhi)
    rlo, rhi = density_ratio(xlo), density_ratio(xhi)
    assert 1 < xlo < xhi < M1_SQ and 1 < plo < phi and 1 < rlo < rhi
    # Positive entropy jump for gamma = 7/5, bounded over the whole interval.
    assert plo**5 > rhi**7
    # Tangential speed is unchanged, normal speed is divided by r,
    # and the sound-speed squared ratio is p/r.
    mlo = (xlo / rhi + (M1_SQ - xhi) * rlo) / phi
    mhi = (xhi / rlo + (M1_SQ - xlo) * rhi) / plo
    print(f'{label}: tan(beta) in ({a}, {b}); exact residual signs from {fa}, {fb}')
    print(f'  Exact p2/p1 bounds: ({plo}, {phi}); decimal display: ({float(plo):.6f}, {float(phi):.6f})')
    print(f'  M2 squared bounds, decimal display: ({float(mlo):.6f}, {float(mhi):.6f}); entropy increases')
    return plo, phi, mlo, mhi


weak = certificate('Weak reflected shock', F(3, 5), F(61, 100))
strong = certificate('Strong reflected shock', F(11), F(111, 10))
assert weak[2] > 1 > strong[3]
gap = strong[0] - weak[1]
assert gap > F(15, 2)
print(f'Same incoming state and wall turn, two exact local solutions: p2/p1 gap exceeds {gap} (> 7.5).')
print('All certificate checks use rational arithmetic; decimals are for display only.')