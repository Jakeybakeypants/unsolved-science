from fractions import Fraction


def joint_distribution(strata):
    joint = {(a, y): Fraction(0) for a in (0, 1) for y in (0, 1)}
    for weight, adoption, control_risk, treated_risk in strata:
        for a, propensity, risk in ((0, 100 - adoption, control_risk),
                                    (1, adoption, treated_risk)):
            joint[a, 1] += weight * Fraction(propensity * risk, 10000)
            joint[a, 0] += weight * Fraction(propensity * (100 - risk), 10000)
    return joint


def average_treatment_effect(strata):
    return sum(weight * Fraction(treated_risk - control_risk, 100)
               for weight, _, control_risk, treated_risk in strata)


# Rows give stratum weight, adoption probability, and outcome risks
# under control and treatment. The last three entries are percentages.
randomized = [(Fraction(1), 50, 20, 80)]
confounded = [(Fraction(1, 2), 5, 16, 4),
              (Fraction(1, 2), 95, 96, 84)]

first = joint_distribution(randomized)
second = joint_distribution(confounded)
assert first == second
assert sum(first.values()) == 1
assert all(0 < row[1] < 100 for row in randomized + confounded)

observed_gap = (first[1, 1] / (first[1, 0] + first[1, 1])
                - first[0, 1] / (first[0, 0] + first[0, 1]))
positive = average_treatment_effect(randomized)
negative = average_treatment_effect(confounded)
assert observed_gap == positive == Fraction(3, 5)
assert negative == Fraction(-3, 25)

print('Exact joint probabilities P(adoption, favorable outcome) in both models:')
for key, probability in first.items():
    print(f'  {key}: {probability}')
print(f'Observed risk difference in both models: {100 * float(observed_gap):+.0f} percentage points')
print(f'Causal risk difference under randomized adoption: {100 * float(positive):+.0f} percentage points')
print(f'Causal risk difference under confounded adoption: {100 * float(negative):+.0f} percentage points')
print(f'Causal effects differ by {100 * float(positive - negative):.0f} percentage points despite identical observable distributions.')
