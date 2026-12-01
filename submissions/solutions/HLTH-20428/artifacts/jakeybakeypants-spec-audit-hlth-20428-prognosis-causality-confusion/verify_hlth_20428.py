from fractions import Fraction as F


def evaluate_model(exposure_probabilities, event_probabilities):
    severity_weights = (F(1, 2), F(1, 2))
    joint = {}
    intervention_risks = {}
    for glucose in (0, 1):
        intervention_risks[glucose] = sum(
            weight * risks[glucose]
            for weight, risks in zip(severity_weights, event_probabilities)
        )
        for event in (0, 1):
            probability = F(0)
            for weight, propensity, risks in zip(
                severity_weights, exposure_probabilities, event_probabilities
            ):
                glucose_probability = propensity if glucose else 1 - propensity
                risk = risks[glucose]
                event_probability = risk if event else 1 - risk
                probability += weight * glucose_probability * event_probability
            joint[glucose, event] = probability
    return joint, intervention_risks


# All inputs are synthetic. Glucose and the adverse outcome are binary.
# The two rows in each risk table correspond to latent severity strata.
model_a = evaluate_model(
    (F(1, 2), F(1, 2)),
    ((F(3, 10), F(1, 2)), (F(3, 10), F(1, 2))),
)
model_b = evaluate_model(
    (F(1, 5), F(4, 5)),
    ((F(1, 5), F(1, 10)), (F(7, 10), F(3, 5))),
)
joint_a, intervention_a = model_a
joint_b, intervention_b = model_b
assert joint_a == joint_b
assert sum(joint_a.values()) == 1

observed_risk = {
    glucose: joint_a[glucose, 1] / (joint_a[glucose, 0] + joint_a[glucose, 1])
    for glucose in (0, 1)
}
observed_difference = observed_risk[1] - observed_risk[0]
effect_a = intervention_a[1] - intervention_a[0]
effect_b = intervention_b[1] - intervention_b[0]
assert (observed_difference, effect_a, effect_b) == (F(1, 5), F(1, 5), -F(1, 10))

brier_a = sum(p * (event - observed_risk[glucose]) ** 2 for (glucose, event), p in joint_a.items())
brier_b = sum(p * (event - observed_risk[glucose]) ** 2 for (glucose, event), p in joint_b.items())
assert brier_a == brier_b == F(23, 100)

print('Synthetic observed counts per 10,000, ordered by glucose then event:')
print([int(10_000 * joint_a[g, y]) for g in (0, 1) for y in (0, 1)])
print(f'Observed adverse-event risks: low {float(observed_risk[0]):.0%}, high {float(observed_risk[1]):.0%}')
print(f'Population Brier score in both models: {float(brier_a):.3f}')
for label, risks, effect in (('A', intervention_a, effect_a), ('B', intervention_b, effect_b)):
    print(f'Model {label} intervention risks: low {float(risks[0]):.0%}, high {float(risks[1]):.0%}; high-minus-low effect {100 * float(effect):+.0f} percentage points')
