from fractions import Fraction


def joint_distribution(strata):
    joint = {}
    for treatment in (0, 1):
        for outcome in (0, 1):
            joint[treatment, outcome] = sum(
                weight * (propensity if treatment else 1 - propensity)
                for weight, propensity, y0, y1 in strata
                if (y1 if treatment else y0) == outcome
            )
    return joint


def average_treatment_effect(strata):
    return sum(weight * (y1 - y0) for weight, _, y0, y1 in strata)


half = Fraction(1, 2)
causal = [
    (Fraction(1, 5), half, 0, 0),
    (Fraction(3, 5), half, 0, 1),
    (Fraction(1, 5), half, 1, 1),
]
confounded = [
    (half, Fraction(1, 5), 0, 0),
    (half, Fraction(4, 5), 1, 1),
]

observed = joint_distribution(causal)
other = joint_distribution(confounded)
assert observed == other
assert all(0 < propensity < 1 for _, propensity, _, _ in causal + confounded)
observed_gap = observed[1, 1] / (observed[1, 0] + observed[1, 1]) - observed[0, 1] / (observed[0, 0] + observed[0, 1])
causal_effect = average_treatment_effect(causal)
confounded_effect = average_treatment_effect(confounded)
assert observed_gap == causal_effect == Fraction(3, 5)
assert confounded_effect == 0
print('Joint probabilities in order (0,0), (0,1), (1,0), (1,1):', ', '.join(str(value) for value in observed.values()))
print('Maximum absolute difference across joint probabilities:', max(abs(observed[key] - other[key]) for key in observed))
print('Observed success-rate gap in both models:', observed_gap)
print('Average treatment effects:', causal_effect, 'and', confounded_effect)
