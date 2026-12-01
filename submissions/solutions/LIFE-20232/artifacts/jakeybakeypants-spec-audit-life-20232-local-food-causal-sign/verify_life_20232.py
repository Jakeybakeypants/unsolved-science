from fractions import Fraction as F


def observational_table(strata):
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, enrollment, p0, p1 in strata:
        for a, pa, py in ((0, 1 - enrollment, p0), (1, enrollment, p1)):
            table[a, 0] += weight * pa * (1 - py)
            table[a, 1] += weight * pa * py
    return table


def risk_difference(table):
    return table[1, 1] / (table[1, 0] + table[1, 1]) - table[0, 1] / (table[0, 0] + table[0, 1])


def causal_effect(strata):
    return sum(weight * (p1 - p0) for weight, _, p0, p1 in strata)


def main():
    # A: enrollment in a local-food procurement program.
    # Y: farm net income increases over 12 months.
    # Each row gives stratum prevalence, enrollment probability,
    # and outcome probabilities under nonenrollment and enrollment.
    # Enrollment is independent of potential outcomes within each stratum.
    randomized = [(F(1), F(1, 2), F(34, 100), F(66, 100))]
    confounded = [
        (F(1, 2), F(4, 5), F(9, 10), F(4, 5)),
        (F(1, 2), F(1, 5), F(1, 5), F(1, 10)),
    ]
    assert all(0 < row[1] < 1 for row in randomized + confounded)
    left = observational_table(randomized)
    right = observational_table(confounded)
    assert left == right
    assert sum(left.values()) == 1
    gap = risk_difference(left)
    effect_left = causal_effect(randomized)
    effect_right = causal_effect(confounded)
    assert gap == effect_left == F(8, 25)
    assert effect_right == F(-1, 10)
    for (a, y), p in left.items():
        print(f'P(A={a}, Y={y}) in both models: {float(p):.2f}')
    print(f'Observed risk difference in both models: {100 * float(gap):+.0f} percentage points')
    print(f'Causal effect in randomized model: {100 * float(effect_left):+.0f} percentage points')
    print(f'Causal effect in confounded model: {100 * float(effect_right):+.0f} percentage points')
    print('Every independent observational holdout of (A, Y) has the same likelihood in both models.')


if __name__ == '__main__':
    main()
