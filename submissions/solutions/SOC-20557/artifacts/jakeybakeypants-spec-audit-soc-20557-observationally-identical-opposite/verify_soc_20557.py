from fractions import Fraction as F


def evaluate(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    intervention_risks = [F(0), F(0)]
    for weight, treatment_probability, risk_0, risk_1 in strata:
        assignment = (1 - treatment_probability, treatment_probability)
        for a, risk in enumerate((risk_0, risk_1)):
            joint[a, 0] += weight * assignment[a] * (1 - risk)
            joint[a, 1] += weight * assignment[a] * risk
            intervention_risks[a] += weight * risk
    predictions = {a: joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)}
    brier = sum(mass * (y - predictions[a]) ** 2 for (a, y), mass in joint.items())
    return joint, predictions, brier, intervention_risks


# A represents an agreement-related policy action. Y represents a diplomatic outcome.
# Each row gives the stratum weight, action propensity, and outcome risks under A=0 and A=1.
random_assignment = [(F(1), F(1, 2), F(1, 4), F(3, 4))]
hidden_confounding = [
    (F(1, 2), F(1, 8), F(7, 48), F(1, 48)),
    (F(1, 2), F(7, 8), F(47, 48), F(41, 48)),
]

joint_a, predictions_a, brier_a, risks_a = evaluate(random_assignment)
joint_b, predictions_b, brier_b, risks_b = evaluate(hidden_confounding)
effect_a = risks_a[1] - risks_a[0]
effect_b = risks_b[1] - risks_b[0]
assert joint_a == joint_b == {(0, 0): F(3, 8), (0, 1): F(1, 8), (1, 0): F(1, 8), (1, 1): F(3, 8)}
assert predictions_a == predictions_b == {0: F(1, 4), 1: F(3, 4)}
assert brier_a == brier_b == F(3, 16)
assert effect_a == F(1, 2) and effect_b == F(-1, 8)
assert effect_a - effect_b == F(5, 8)

print('Shared observed joint probabilities', {cell: str(mass) for cell, mass in joint_a.items()})
print('Shared observed risk difference', predictions_a[1] - predictions_a[0])
print('Shared population Brier score', brier_a)
print(f'Causal effect under random assignment {float(effect_a):+.1%}')
print(f'Causal effect under hidden confounding {float(effect_b):+.1%}')
print(f'Causal effect gap {100 * float(effect_a - effect_b):.1f} percentage points')
