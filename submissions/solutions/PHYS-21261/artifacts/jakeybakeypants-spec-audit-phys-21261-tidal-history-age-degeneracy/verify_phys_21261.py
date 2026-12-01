from fractions import Fraction


# Circular tidal model with constant planetary spin and a shared response.
# In the coordinate x = a^(13/2), the inward and outward rates are constant.
# Radii are in km, time is in Myr, and the inputs are illustrative.
present_x = (97**13, 153**13)
synchronous_x = 143**13
phobos_drift = Fraction(-18)
phobos_x_rate = Fraction(13, 2) * 97**11 * phobos_drift
deimos_mass_ratio = Fraction(7, 50)
x_rates = (phobos_x_rate, -phobos_x_rate * deimos_mass_ratio)


def make_history(age):
    return tuple(x - rate * age for x, rate in zip(present_x, x_rates))


def observe(initial_x, age):
    endpoint = tuple(x + rate * age for x, rate in zip(initial_x, x_rates))
    assert endpoint == present_x
    radial_drifts = tuple(
        Fraction(2, 13) * rate / root**11
        for rate, root in zip(x_rates, (97, 153))
    )
    return endpoint, radial_drifts


def radius_km(x):
    return float(x)**(2 / 13)


ages = (100, 1000)
young, old = (make_history(age) for age in ages)
assert observe(young, ages[0]) == observe(old, ages[1])
assert 0 < present_x[0] < young[0] < old[0] < synchronous_x
assert synchronous_x < old[1] < young[1] < present_x[1]
assert old[0] * 10**13 > young[0] * 11**13
_, drifts = observe(young, ages[0])
assert drifts[0] == phobos_drift
assert drifts[1] > 0
print('Both histories match both present radii and both radial drifts exactly.')
print(f'Present radii: {97**2} km and {153**2} km')
print(f'Present radial drifts: {drifts[0]} and {drifts[1]} km/Myr (exact)')
for age, initial in zip(ages, (young, old)):
    print(f'Age {age} Myr: initial radii {radius_km(initial[0]):.2f} km and {radius_km(initial[1]):.2f} km')
print(f'Phobos initial radius difference: {radius_km(old[0]) - radius_km(young[0]):.2f} km')
print('Exact bound: the older initial Phobos radius exceeds 1.21 times the younger one.')
