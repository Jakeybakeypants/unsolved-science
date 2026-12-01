from fractions import Fraction as F
from math import sqrt


def summarize(strata):
    # Each stratum gives its population share, exposure probability,
    # and positive response probabilities under control and exposure.
    joint = {(d, y): F(0) for d in (0, 1) for y in (0, 1)}
    effect = F(0)
    for share, propensity, control, exposed in strata:
        assert 0 < propensity < 1
        assert 0 <= control <= 1 and 0 <= exposed <= 1
        for d, weight, outcome in ((0, 1 - propensity, control), (1, propensity, exposed)):
            joint[d, 0] += share * weight * (1 - outcome)
            joint[d, 1] += share * weight * outcome
        effect += share * (exposed - control)
    assert sum(joint.values()) == 1
    return joint, effect


randomized = [(F(1), F(1, 2), F(11, 40), F(31, 40))]
confounded = [
    (F(1, 2), F(1, 10), F(1, 5), F(1, 10)),
    (F(1, 2), F(9, 10), F(19, 20), F(17, 20)),
]
first, first_effect = summarize(randomized)
second, second_effect = summarize(confounded)
assert first == second
assert (first_effect, second_effect) == (F(1, 2), F(-1, 10))

rates = [first[d, 1] / (first[d, 0] + first[d, 1]) for d in (0, 1)]
difference = rates[1] - rates[0]
assert difference == F(1, 2)
for (d, y), probability in first.items():
    print(f'Both worlds P(exposure={d}, positive_report={y}) = {float(probability):.4f}')
print(f'Shared observed difference = {100 * float(difference):+.1f} percentage points')

# Use a hypothetical sample with counts matching the common distribution.
sample_size = 4000
counts = {cell: sample_size * probability for cell, probability in first.items()}
assert all(count.denominator == 1 for count in counts.values())
standard_error = sqrt(sum(float(rate * (1 - rate) / (counts[d, 0] + counts[d, 1])) for d, rate in enumerate(rates)))
lower = float(difference) - 1.96 * standard_error
upper = float(difference) + 1.96 * standard_error
print(f'Illustrative 95% interval for the observed difference: {100 * lower:.1f} to {100 * upper:.1f} percentage points')
print(f'True average causal effect with randomized exposure = {100 * float(first_effect):+.1f} percentage points')
print(f'True average causal effect with confounded exposure = {100 * float(second_effect):+.1f} percentage points')