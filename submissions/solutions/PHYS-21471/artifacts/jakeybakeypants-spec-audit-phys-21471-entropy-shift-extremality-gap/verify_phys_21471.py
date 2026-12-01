from fractions import Fraction
from math import isqrt


def horizon_radius(mass, charge):
    discriminant = mass * mass - charge * charge
    root = isqrt(discriminant)
    assert root * root == discriminant
    return mass + root


# Four-dimensional asymptotically flat Einstein-Maxwell gravity.
# Use units with G = 1 and normalize charge so M_ext = abs(Q).
# A constant Gauss-Bonnet coupling adds a Wald entropy term on a
# spherical horizon and leaves the bulk field equations unchanged.
# In the convention S/pi = r_plus^2 + 4*alpha, choose alpha = 1.
alpha = 1
mass, charge = 5, 3
radius = horizon_radius(mass, charge)
entropy_before = radius * radius
entropy_after = entropy_before + 4 * alpha
extremal_mass_before = abs(charge)
extremal_mass_after = abs(charge)
assert entropy_after - entropy_before == 4
assert extremal_mass_after - extremal_mass_before == 0
print(f'At fixed M={mass}, Q={charge}: S/pi = {entropy_before} -> {entropy_after}')
print(f'At Q={charge}: extremal mass = {extremal_mass_before} -> {extremal_mass_after}')
print(f'Extremal charge-to-mass ratio = {Fraction(abs(charge), extremal_mass_after)}')

# Exact near-extremal sequence at Q = 1, with x approaching 1 from above.
# Parameterize the two horizon radii as x and 1/x.
# The Hawking temperature satisfies 4*pi*T = (r_plus-r_minus)/r_plus^2.
previous = None
for n in (10, 100, 1000):
    r_plus = Fraction(n + 1, n)
    r_minus = 1 / r_plus
    assert r_plus * r_minus == 1
    mass = (r_plus + r_minus) / 2
    entropy_correction = 4 * alpha
    temperature_entropy_product = (r_plus - r_minus) * entropy_correction / (4 * r_plus**2)
    upper_bound = Fraction(2 * alpha, n)
    assert mass > 1
    assert 0 < temperature_entropy_product < upper_bound
    assert previous is None or temperature_entropy_product < previous
    previous = temperature_entropy_product
    print(f'n={n}, M-1={mass-1}, delta(S/pi)={entropy_correction}, T*deltaS={temperature_entropy_product} < {upper_bound}')
print('For every n >= 1, T*deltaS = alpha*n*(2*n+1)/(n+1)^3 < 2*alpha/n and tends to zero.')
print('A strictly positive exact entropy correction coexists with exactly zero extremality shift.')
