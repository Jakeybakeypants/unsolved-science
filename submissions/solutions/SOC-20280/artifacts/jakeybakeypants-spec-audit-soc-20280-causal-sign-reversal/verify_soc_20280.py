from fractions import Fraction


def observational_law(strata):
    cells = {(a, y): Fraction(0) for a in (0, 1) for y in (0, 1)}
    for weight, exposure, risk0, risk1 in strata:
        for a, assignment, risk in ((0, 1 - exposure, risk0), (1, exposure, risk1)):
            cells[a, 1] += weight * assignment * risk
            cells[a, 0] += weight * assignment * (1 - risk)
    return cells


def average_effect(strata):
    return sum(weight * (risk1 - risk0) for weight, _, risk0, risk1 in strata)


if __name__ == '__main__':
    f = Fraction
    # A is multinational participation. Y is success on a prespecified endpoint.
    # Each row gives stratum weight, exposure probability, and risks under A=0 and A=1.
    # Assignment is independent of the potential outcomes within each stratum.
    randomized = [(f(1), f(1, 2), f(8, 25), f(29, 50))]
    targeted = [
        (f(1, 2), f(1, 5), f(1, 5), f(1, 10)),
        (f(1, 2), f(4, 5), f(4, 5), f(7, 10)),
    ]
    observed = observational_law(randomized)
    assert observed == observational_law(targeted)
    assert sum(observed.values()) == 1
    assert all(0 < exposure < 1 for _, exposure, _, _ in randomized + targeted)
    risk0 = observed[0, 1] / (observed[0, 0] + observed[0, 1])
    risk1 = observed[1, 1] / (observed[1, 0] + observed[1, 1])
    gap = risk1 - risk0
    randomized_effect = average_effect(randomized)
    targeted_effect = average_effect(targeted)
    assert gap == randomized_effect == f(13, 50)
    assert targeted_effect == -f(1, 10)
    for (a, y), probability in observed.items():
        print(f'Both worlds: P(A={a}, Y={y}) = {probability}')
    print(f'Observed success risks: {risk0:.0%} without participation, {risk1:.0%} with participation')
    print(f'Observed risk difference in both worlds: {float(gap) * 100:+.0f} pp')
    print(f'Causal risk difference with random assignment: {float(randomized_effect) * 100:+.0f} pp')
    print(f'Causal risk difference with targeted assignment: {float(targeted_effect) * 100:+.0f} pp')
