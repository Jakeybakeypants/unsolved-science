from fractions import Fraction as F


def observed_joint(model):
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                weight * (p if a else 1 - p) * (risk[a] if y else 1 - risk[a])
                for weight, p, risk in model
            )
    return joint


def acquisition_effect(model):
    return sum(weight * (risk[1] - risk[0]) for weight, _, risk in model)


# Each row gives the stratum weight, acquisition probability, and
# reproductive success probabilities under no acquisition and acquisition.
benefit = [(F(1), F(1, 2), (F(1, 5), F(4, 5)))]
confounded_harm = [
    (F(1, 2), F(1, 10), (F(3, 25), F(2, 25))),
    (F(1, 2), F(9, 10), (F(23, 25), F(22, 25))),
]

p = observed_joint(benefit)
q = observed_joint(confounded_harm)
tv = sum(abs(p[cell] - q[cell]) for cell in p) / 2
conditional = [p[a, 1] / (p[a, 0] + p[a, 1]) for a in (0, 1)]
observed_gap = conditional[1] - conditional[0]
causal_benefit = acquisition_effect(benefit)
causal_harm = acquisition_effect(confounded_harm)
assert tv == 0
assert observed_gap == causal_benefit == F(3, 5)
assert causal_harm == -F(1, 25)
assert all(risk[1] - risk[0] == causal_harm for _, _, risk in confounded_harm)

print('Rows: acquisition absent/present; columns: reproductive success absent/present')
for label, table in (('Benefit', p), ('Confounded harm', q)):
    print(label, [[str(table[a, y]) for y in (0, 1)] for a in (0, 1)])
print(f'Exact total variation distance: {tv}')
print(f'Observed reproductive success gap in both models: {float(observed_gap):+.0%}')
print(f'Causal gap in benefit model: {float(causal_benefit):+.0%}')
print(f'Causal gap in confounded harm model: {float(causal_harm):+.0%}')
print(f'Causal effects differ by {float(causal_benefit - causal_harm) * 100:.0f} percentage points')
print('No sample size or held-out split of these two observables can distinguish the models.')
