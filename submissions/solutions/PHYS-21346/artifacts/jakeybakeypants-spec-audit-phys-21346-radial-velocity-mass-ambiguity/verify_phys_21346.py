from fractions import Fraction as Q


def orbit(primary, secondary, separation, sin_i, cos_i):
    # Circular Newtonian orbit with G = 1 in consistent mass, length, and time units.
    # The RV curves are gamma + K1*sin(omega*t + phase) and
    # gamma - K2*sin(omega*t + phase). Both use gamma = phase = 0.
    assert sin_i**2 + cos_i**2 == 1
    total = primary + secondary
    omega_squared = Q(total, separation**3)
    k1_over_omega = separation * sin_i * Q(secondary, total)
    k2_over_omega = separation * sin_i * Q(primary, total)
    return omega_squared, k1_over_omega, k2_over_omega


a = orbit(54, 27, 3, Q(4, 5), Q(3, 5))
b = orbit(128, 64, 4, Q(3, 5), Q(4, 5))
assert a == b == (Q(3), Q(4, 5), Q(8, 5))
# Positive omega, equal amplitudes, and equal phases imply equality at every time.
omega_squared, k1, k2 = a
projected_total_mass = omega_squared * (k1 + k2)**3
projected_primary_mass = projected_total_mass * k2 / (k1 + k2)
assert projected_primary_mass == 54 * Q(4, 5)**3 == 128 * Q(3, 5)**3
assert 54 < 100 < 128
minimax_error = Q(128 - 54, 2)
assert minimax_error == 37
print(f'Identical complete RV curves: omega^2={omega_squared}, K1/omega={k1}, K2/omega={k2}')
print(f'Identical projected primary mass M1*sin(i)^3 = {projected_primary_mass} solar masses')
print(f'True primary masses: 54 vs 128 solar masses; ratio = {Q(128, 54)}')
print('The two exact fits give opposite answers to whether the primary exceeds 100 solar masses.')
print(f'Any single RV-only primary-mass estimate has worst-case absolute error >= {minimax_error} solar masses on this pair.')
