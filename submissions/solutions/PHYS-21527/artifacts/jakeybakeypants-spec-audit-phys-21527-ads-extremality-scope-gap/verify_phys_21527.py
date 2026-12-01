from fractions import Fraction as F


def extremal_point(t):
    # Four-dimensional RN-AdS with L=1 and charge normalized by the Q squared term.
    # Rational parametrization of y squared = 1 + 3 r squared.
    den = 1 - 3 * t**2
    r = 2 * t / den
    y = (1 + 3 * t**2) / den
    charge = r * y
    mass = r * (1 + 2 * r**2)
    assert y**2 == 1 + 3 * r**2
    assert 1 - 2 * mass / r + charge**2 / r**2 + r**2 == 0
    assert 2 * mass / r**2 - 2 * charge**2 / r**3 + 2 * r == 0
    return r, charge, mass, y


r_big, Q_big, M_big, _ = extremal_point(F(1, 3))
_, Q_after, M_after, _ = extremal_point(F(8, 25))
r_small, Q_small, _, mu_small = extremal_point(F(1, 6))
q = Q_big - Q_after
state_ratio = F(5, 4)
m = state_ratio * q
assert 0 < q < Q_small < Q_big

big_ratio = (M_big - M_after) / q
# Along the extremal curve, dM/dr = 1 + 6 r squared and
# dQ/dr = (1 + 6 r squared) / y, so dM/dQ = y increases with Q.
# The initial slope therefore bounds the small-hole finite secant from above.
assert mu_small == F(13, 11)
flat_ratio = F(1)
assert big_ratio > state_ratio > mu_small > flat_ratio
assert (M_big - M_after) - m > 0
assert q * mu_small - m == -F(3, 44) * q
assert q * flat_ratio - m == -q / 4

print(f'Test state: q={q}, m/q={state_ratio}')
print(f'PASS: at r/L={r_big}, exact finite mass-drop ratio = {big_ratio}')
print(f'FAIL: at r/L={r_small}, same-charge mass-drop ratio is at most {mu_small}')
print(f'FAIL: flat-space extremal mass-drop ratio = {flat_ratio}')
print('The tests compare kinematic energy budgets only, not dynamical decay or a holographic proof.')
