from fractions import Fraction as Q

# Idealized fixed-mass pre-main-sequence contraction with no nuclear heating.
# Choose units in which E = -1/R and L = R^2 at fixed effective temperature.
# With x = 1/R, energy conservation gives dx/dt = 1/x^2.
# Integration gives t = (x^3 - x0^3)/3, with t = 0 at x0.

def state(x, x0):
    radius = 1 / x
    luminosity = radius ** 2
    dx_dt = 1 / x ** 2
    dt_dx = x ** 2
    d_energy_dx = -Q(1)
    d_radius_dt = -dx_dt / x ** 2
    d_luminosity_dt = 2 * radius * d_radius_dt
    energy = -x
    radiated_energy = x - x0
    assert dt_dx * dx_dt == 1
    assert d_energy_dx * dx_dt == -luminosity
    assert energy + radiated_energy == -x0
    return radius, luminosity, d_radius_dt, d_luminosity_dt

ages = []
endpoints = []
for initial_radius in (Q(2), Q(5, 4)):
    x0 = 1 / initial_radius
    assert x0 < 1
    for i in range(17):
        state(x0 + (1 - x0) * Q(i, 16), x0)
    endpoint = state(Q(1), x0)
    age = (1 - x0 ** 3) / 3
    ages.append(age)
    endpoints.append(endpoint)
    print(f'Initial radius {initial_radius}: exact age {age}; radiated energy {1 - x0}')

assert endpoints[0] == endpoints[1] == (1, 1, -1, -2)
assert ages == [Q(7, 24), Q(61, 375)]
ratio = ages[0] / ages[1]
assert ratio == Q(875, 488)
print('Identical endpoint (radius, luminosity, radius rate, luminosity rate):', ', '.join(map(str, endpoints[0])))
print(f'Exact age ratio: {ratio}; relative age difference: {100 * (ratio - 1)} percent of the shorter age')
print('Exact energy conservation and identical endpoint observables do not pin down elapsed age without an initial boundary.')