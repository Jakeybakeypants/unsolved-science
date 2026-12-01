from fractions import Fraction as F


def observed_joint(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, propensity, risk_control, risk_treated in strata:
        for a, exposure_prob, risk in ((0, 1 - propensity, risk_control), (1, propensity, risk_treated)):
            joint[a, 0] += weight * exposure_prob * (1 - risk)
            joint[a, 1] += weight * exposure_prob * risk
    return joint


def causal_effect(strata):
    return sum(weight * (risk_treated - risk_control)
               for weight, _, risk_control, risk_treated in strata)


randomized = [(F(1), F(1, 2), F(9, 50), F(39, 50))]
confounded = [
    (F(1, 2), F(1, 10), F(1, 10), F(3, 50)),
    (F(1, 2), F(9, 10), F(9, 10), F(43, 50)),
]
first = observed_joint(randomized)
second = observed_joint(confounded)
assert first == second == {(0, 0): F(41, 100), (0, 1): F(9, 100), (1, 0): F(11, 100), (1, 1): F(39, 100)}

def risk(a):
    return first[a, 1] / (first[a, 0] + first[a, 1])


observed = risk(1) - risk(0)
effect_first = causal_effect(randomized)
effect_second = causal_effect(confounded)
assert observed == effect_first == F(3, 5)
assert effect_second == -F(1, 25)
print('Rows are participation 0 and 1. Columns are outcome 0 and 1.')
for a in (0, 1):
    print(' '.join(f'{float(first[a, y]):.2f}' for y in (0, 1)))
print('Maximum joint-cell discrepancy:', max(abs(first[key] - second[key]) for key in first))
print(f'Observed risk difference in both models: {float(observed):+.0%}')
print(f'Randomized model causal risk difference: {float(effect_first):+.0%}')
print(f'Confounded model causal risk difference: {float(effect_second):+.0%}')
print(f'Causal risk difference gap: {100 * float(effect_first - effect_second):.0f} percentage points')
