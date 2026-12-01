from fractions import Fraction as F

# Each row gives the stratum weight, supplementation probability,
# and cancer risks under no supplementation and supplementation.
protective = [(F(1), F(1, 2), F(5, 100), F(3, 100))]
harmful = [
    (F(1, 2), F(4, 5), F(1, 100), F(2, 100)),
    (F(1, 2), F(1, 5), F(6, 100), F(7, 100)),
]


def observed_joint(model):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, propensity, risk0, risk1 in model:
        for a, probability, risk in ((0, 1 - propensity, risk0), (1, propensity, risk1)):
            joint[a, 0] += weight * probability * (1 - risk)
            joint[a, 1] += weight * probability * risk
    return joint


def intervention_risks(model):
    return tuple(sum(row[0] * row[2 + a] for row in model) for a in (0, 1))


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


joint = observed_joint(protective)
assert joint == observed_joint(harmful)
assert sum(joint.values()) == 1
print('Shared observed joint law (supplementation, cancer):', joint)

predictions = tuple(joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1))
prevalence = sum(joint[a, 1] for a in (0, 1))

for label, model, expected_effect in (
    ('Protective model', protective, F(-2, 100)),
    ('Harmful model', harmful, F(1, 100)),
):
    observed = observed_joint(model)
    baseline_score = brier(observed, (prevalence, prevalence))
    predictor_score = brier(observed, predictions)
    assert (baseline_score, predictor_score) == (F(384, 10000), F(383, 10000))
    assert predictor_score < baseline_score
    risk0, risk1 = intervention_risks(model)
    assert risk1 - risk0 == expected_effect
    print(f'{label}: Brier {float(baseline_score):.4f} to {float(predictor_score):.4f}; '
          f'intervention risks {float(risk0):.1%} to {float(risk1):.1%}; '
          f'causal risk difference {float(100 * (risk1 - risk0)):+.1f} percentage points')
