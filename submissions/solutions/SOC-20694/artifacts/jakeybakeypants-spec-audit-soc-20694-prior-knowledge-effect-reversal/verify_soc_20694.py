from fractions import Fraction

F = Fraction


def observational_joint(strata):
    joint = {(k, y): F(0) for k in (0, 1) for y in (0, 1)}
    for weight, p_k1, p_y_by_k in strata:
        for k, p_k in enumerate((1 - p_k1, p_k1)):
            p_y1 = p_y_by_k[k]
            joint[k, 0] += weight * p_k * (1 - p_y1)
            joint[k, 1] += weight * p_k * p_y1
    return joint


def intervention_rate(strata, k):
    return sum(weight * p_y_by_k[k] for weight, _, p_y_by_k in strata)


positive_effect_model = [(F(1), F(1, 2), (F(5, 16), F(9, 16)))]
negative_effect_model = [
    (F(1, 2), F(1, 8), (F(1, 4), F(1, 8))),
    (F(1, 2), F(7, 8), (F(3, 4), F(5, 8))),
]

joint = observational_joint(positive_effect_model)
assert joint == observational_joint(negative_effect_model)
assert sum(joint.values()) == 1
observed_rates = [joint[k, 1] / (joint[k, 0] + joint[k, 1]) for k in (0, 1)]
observed_gap = observed_rates[1] - observed_rates[0]
assert observed_gap == F(1, 4)

print('K = high prior physics knowledge, Y = acceptable hypothesis on an open-ended task')
for (k, y), probability in joint.items():
    print(f'Shared P(K={k}, Y={y}) = {probability}')
print(f'Shared observed success rates: K=0 {observed_rates[0]}, K=1 {observed_rates[1]}')
print(f'Shared observational gap: {float(observed_gap):+.1%} in probability units')

for label, model, expected in (
    ('Model A', positive_effect_model, F(1, 4)),
    ('Model B', negative_effect_model, -F(1, 8)),
):
    low, high = (intervention_rate(model, k) for k in (0, 1))
    effect = high - low
    assert effect == expected
    print(f'{label}: P(Y=1 | do(K=0)) = {low}, P(Y=1 | do(K=1)) = {high}')
    print(f'{label}: causal effect = {effect} ({100 * float(effect):+.1f} percentage points)')
