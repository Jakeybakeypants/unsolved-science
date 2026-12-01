from fractions import Fraction as F
from itertools import product


def observables_and_effect(strata):
    # Each row gives the stratum weight, adoption probability, and two
    # engagement probabilities under intervention within that stratum.
    joint = {(a, y): F(0) for a, y in product(range(2), repeat=2)}
    effect = F(0)
    assert sum(row[0] for row in strata) == 1
    for weight, adopt, y0, y1 in strata:
        assert 0 < adopt < 1
        effect += weight * (y1 - y0)
        for a, y in joint:
            adoption_probability = adopt if a else 1 - adopt
            engagement_probability = y1 if a else y0
            joint[a, y] += weight * adoption_probability * (
                engagement_probability if y else 1 - engagement_probability
            )
    return joint, effect


positive = [(F(1), F(1, 2), F(1, 5), F(4, 5))]
negative = [
    (F(1, 2), F(1, 10), F(1, 9), F(0)),
    (F(1, 2), F(9, 10), F(1), F(8, 9)),
]
positive_joint, positive_effect = observables_and_effect(positive)
negative_joint, negative_effect = observables_and_effect(negative)
assert positive_joint == negative_joint
assert positive_effect == F(3, 5)
assert negative_effect == -F(1, 9)
observed_rates = [
    positive_joint[a, 1] / (positive_joint[a, 0] + positive_joint[a, 1])
    for a in range(2)
]
observed_gap = observed_rates[1] - observed_rates[0]
assert observed_gap == F(3, 5)
for (a, y), probability in positive_joint.items():
    print(f'Both models: P(adoption={a}, engagement={y}) = {probability}')
print(f'Observed engagement gap in both models: {observed_gap}')
print(f'Interventional engagement gap in model A: {positive_effect}')
print(f'Interventional engagement gap in model B: {negative_effect}')
