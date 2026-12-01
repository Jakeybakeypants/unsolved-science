from fractions import Fraction


def audit_model(weights):
    # Each event chooses one of three axes and one pair of hop signs.
    # The ions occupy separate periodic sublattices and have equal charge.
    signs = ((1, 1), (-1, -1), (1, -1), (-1, 1))
    total = 3 * sum(weights)
    marginal = [{}, {}]
    tracer_msd = [Fraction(0), Fraction(0)]
    charge_msd = Fraction(0)
    cross_correlation = Fraction(0)
    for axis in range(3):
        for (s1, s2), weight in zip(signs, weights):
            p = Fraction(weight, total)
            for ion, sign in enumerate((s1, s2)):
                key = (axis, sign)
                marginal[ion][key] = marginal[ion].get(key, 0) + p
                tracer_msd[ion] += p * sign**2
            charge_msd += p * (s1 + s2)**2
            cross_correlation += p * s1 * s2
    # Unit hop length, unit total Poisson event rate, unit ion charge.
    # Independent centered events give MSD slopes equal to event moments.
    tracer_d = tuple(value / 6 for value in tracer_msd)
    reduced_sigma = charge_msd / 6
    return marginal, tracer_d, reduced_sigma, cross_correlation


reference = audit_model((10, 10, 10, 10))
proxy = audit_model((1, 1, 19, 19))
assert reference[0] == proxy[0]
assert reference[1] == proxy[1] == (Fraction(1, 6), Fraction(1, 6))
assert reference[2] == Fraction(1, 3)
assert proxy[2] == Fraction(1, 30)
assert reference[3] == 0 and proxy[3] == Fraction(-9, 10)
relative_error = abs(proxy[2] - reference[2]) / reference[2]
assert relative_error == Fraction(9, 10)
print('Single-ion jump laws: identical for both ions (exact)')
print(f'Tracer diffusivity: {reference[1][0]} in both models; relative error 0%')
print(f'Inter-ion displacement cross moment per event: {reference[3]} vs {proxy[3]}')
print(f'Scaled ionic conductivity: {reference[2]} vs {proxy[2]}')
print(f'Conductivity ratio: {reference[2] / proxy[2]}; relative error: {100 * relative_error}%')
