from fractions import Fraction
from itertools import product


def analyze(confounded):
    observed = {(t, y): Fraction(0) for t, y in product(range(2), repeat=2)}
    intervention_means = [Fraction(0), Fraction(0)]
    for baseline, noise in product(range(2), repeat=2):
        weight = Fraction(1 if noise else 4, 10)
        if confounded:
            treatment = baseline ^ noise
            outcome = baseline
            potential_outcomes = (baseline, baseline)
        else:
            treatment = baseline
            outcome = treatment ^ noise
            potential_outcomes = (noise, 1 ^ noise)
        observed[treatment, outcome] += weight
        for assigned, potential_outcome in enumerate(potential_outcomes):
            intervention_means[assigned] += weight * potential_outcome
    conditional_means = [observed[t, 1] / (observed[t, 0] + observed[t, 1]) for t in range(2)]
    observed_gap = conditional_means[1] - conditional_means[0]
    causal_effect = intervention_means[1] - intervention_means[0]
    return observed, observed_gap, causal_effect


causal_table, causal_gap, causal_effect = analyze(False)
confounded_table, confounded_gap, confounded_effect = analyze(True)
total_variation = sum(abs(causal_table[cell] - confounded_table[cell]) for cell in causal_table) / 2
assert sum(causal_table.values()) == sum(confounded_table.values()) == 1
assert total_variation == 0
assert causal_gap == confounded_gap == Fraction(3, 5)
assert causal_effect == Fraction(3, 5) and confounded_effect == 0
print('Synthetic stratification example with a binary exposure and outcome')
print(f'Observational total variation distance: {total_variation}')
print(f'Observed outcome gap in both models: {float(causal_gap):.0%}')
print(f'Interventional effect in the causal model: {float(causal_effect):.0%}')
print(f'Interventional effect in the confounded model: {float(confounded_effect):.0%}')
print('Any reproducibility screen using only independent observational pairs has the same input distribution under both models at every sample size.')
