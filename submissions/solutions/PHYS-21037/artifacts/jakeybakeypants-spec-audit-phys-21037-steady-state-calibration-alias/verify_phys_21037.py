from fractions import Fraction
from math import expm1

DX = 100
SQRT_AREA_RATIO = (1, 2, 3, 4)
DROP = 2.0
YEARS = 500


def equilibrium_profile(uplift, erodibility):
    # Each node drains to the next node. The final node is the fixed outlet.
    # Stream-power law: dz/dt = U - K * sqrt(A/A0) * (z - z_next) / DX.
    profile = [Fraction(0)]
    for area_factor in reversed(SQRT_AREA_RATIO):
        profile.append(profile[-1] + DX * uplift / (erodibility * area_factor))
    return tuple(reversed(profile))


def downstream_lowering(erodibility):
    # After an instantaneous outlet drop, the adjoining node relaxes exactly
    # to its previous equilibrium height minus DROP, with U unchanged.
    rate = float(erodibility) * SQRT_AREA_RATIO[-1] / DX
    return -DROP * expm1(-rate * YEARS)


slow = (Fraction(1, 1000), Fraction(1, 100))
fast = tuple(10 * value for value in slow)
profile_slow = equilibrium_profile(*slow)
profile_fast = equilibrium_profile(*fast)
rmse_squared = sum((a - b) ** 2 for a, b in zip(profile_slow[:-1], profile_fast[:-1])) / len(SQRT_AREA_RATIO)
lowering_slow = downstream_lowering(slow[1])
lowering_fast = downstream_lowering(fast[1])
gap = lowering_fast - lowering_slow
assert rmse_squared == 0
assert 1.36 < gap < 1.37
print('Equilibrium elevation RMSE: exactly 0 m across four non-outlet nodes')
print(f'After a {DROP:g} m outlet drop, lowering at the adjoining node after {YEARS} years:')
print(f'  Slow model: {lowering_slow:.6f} m')
print(f'  Fast model: {lowering_fast:.6f} m')
print(f'Transient prediction gap: {gap:.6f} m')
