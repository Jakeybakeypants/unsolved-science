from fractions import Fraction


def curvature_coefficient(mu):
    # For f = 1 - mu/r^2 in five dimensions, these are the
    # coefficients of r^-4 in f'', f'/r, and (1-f)/r^2.
    radial, mixed, angular = -6 * mu, 2 * mu, mu
    # The two independent vacuum equations vanish identically.
    assert radial + 3 * mixed == 0
    assert 2 * angular - mixed == 0
    return radial**2 + 6 * mixed**2 + 12 * angular**2


def lapse(mu, radius):
    return 1 - Fraction(mu) / radius**2


def main():
    positive_mass = 4
    negative_mass = -4
    coefficient = curvature_coefficient(positive_mass)
    assert coefficient == curvature_coefficient(negative_mass) == 1152
    print(f'Both vacuum metrics have exactly K(r) = {coefficient}/r^8 for every r > 0')

    horizon = Fraction(2)
    radius = Fraction(1)
    assert lapse(positive_mass, horizon) == 0
    print(f'Positive mass has a future horizon at r = {horizon}')
    print('Negative mass has f(r) = 1 + 4/r^2 > 1 at every r > 0')

    trapped_slope = lapse(positive_mass, radius) / 2
    escape_slope = lapse(negative_mass, radius) / 2
    assert trapped_slope == Fraction(-3, 2)
    assert escape_slope == Fraction(5, 2)
    print(f'At r = {radius}, both have K = {coefficient / radius**8}')
    print(f'Outgoing null dr/dv at that radius is {trapped_slope} versus {escape_slope}')
    print('For negative mass, dr/dv > 1/2 everywhere, so outgoing rays reach arbitrarily large r')
    print('An evaluator given only K(r) receives identical data for opposite visibility outcomes')


if __name__ == '__main__':
    main()
