from fractions import Fraction as Q


def population(retained_remnants):
    # Idealized integrated-light model: fixed luminous stars, isolated dark remnants,
    # and no dynamical, lensing, or accretion observables.
    spectrum_per_star = (Q(1, 8), Q(1, 4), Q(1, 2), Q(1, 8))
    spectrum = tuple(100 * band for band in spectrum_per_star)
    mass = 100 + 10 * retained_remnants
    return spectrum, mass, Q(mass) / sum(spectrum)


def acceptable_mass_interval(mass, tolerance):
    return (mass * (1 - tolerance), mass * (1 + tolerance))


def main():
    light_a, mass_a, ml_a = population(0)
    light_b, mass_b, ml_b = population(10)
    # An illustrative exact light-only check, not the pending repository adapter.
    residual = sum(abs(a - b) for a, b in zip(light_a, light_b, strict=True))
    assert residual == 0
    assert ml_b == 2 * ml_a
    low = acceptable_mass_interval(mass_a, Q(1, 4))
    high = acceptable_mass_interval(mass_b, Q(1, 4))
    assert low[1] < high[0]
    # Both cases give any light-only estimator the same input. The smallest
    # worst-case relative error occurs where the two error bounds meet.
    bound = Q(mass_b - mass_a, mass_b + mass_a)
    low_opt = acceptable_mass_interval(mass_a, bound)
    high_opt = acceptable_mass_interval(mass_b, bound)
    assert bound == Q(1, 3) and low_opt[1] == high_opt[0]
    print('Exact summed absolute spectral residual:', residual)
    print(f'Present masses: {mass_a} vs {mass_b}; mass-to-light ratios: {ml_a} vs {ml_b}')
    print(f'At 25 percent relative tolerance, allowed mass intervals are [{low[0]}, {low[1]}] and [{high[0]}, {high[1]}]')
    print('Best possible worst-case relative error from light alone:', bound)


if __name__ == '__main__':
    main()
