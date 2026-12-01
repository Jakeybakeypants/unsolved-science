from fractions import Fraction as F
from math import sqrt

# A is posture regimen, Y is incident TMD, and U is an unmeasured baseline factor.
# Both models give U probability 1/2 and overlap on posture within each U level.
posture_probability = (F(1, 5), F(4, 5))
risk_positive = ((F(1, 5), F(1, 5)), (F(1, 2), F(1, 2)))
risk_negative = ((F(8, 100), F(68, 100)), (F(2, 100), F(62, 100)))


def observed_joint(risk):
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                F(1, 2)
                * (p if a else 1 - p)
                * (risk[a][u] if y else 1 - risk[a][u])
                for u, p in enumerate(posture_probability)
            )
    return joint


def intervention_difference(risk):
    return sum((risk[1][u] - risk[0][u]) / 2 for u in (0, 1))


positive_joint = observed_joint(risk_positive)
negative_joint = observed_joint(risk_negative)
assert positive_joint == negative_joint
assert sum(positive_joint.values()) == 1

n = 10000
counts = {cell: n * p for cell, p in positive_joint.items()}
assert all(c.denominator == 1 for c in counts.values())
assert list(counts.values()) == [4000, 1000, 2500, 2500]
group_size = {a: counts[a, 0] + counts[a, 1] for a in (0, 1)}
observed_risk = {a: counts[a, 1] / group_size[a] for a in (0, 1)}
observed_difference = observed_risk[1] - observed_risk[0]
pooled = (counts[0, 1] + counts[1, 1]) / n
se = sqrt(float(pooled * (1 - pooled) * sum(1 / m for m in group_size.values())))
z = float(observed_difference) / se
positive_effect = intervention_difference(risk_positive)
negative_effect = intervention_difference(risk_negative)
assert observed_difference == positive_effect == F(3, 10)
assert negative_effect == -F(3, 50)
assert z > 30

print('Exactly identical observed 2x2 probability tables in both models.')
print('Illustrative counts at n = 10000 (rows: posture 0 and 1; columns: no TMD and TMD):')
for a in (0, 1):
    print(*(int(counts[a, y]) for y in (0, 1)))
print(f'Observed risk difference: {float(observed_difference):+.1%}; pooled two-proportion z = {z:.2f}')
print(f'Interventional risk difference, model 1: {float(positive_effect):+.1%}')
print(f'Interventional risk difference, model 2: {float(negative_effect):+.1%}')
print('The full observed distribution agrees exactly, so more observations of these variables cannot identify the causal sign.')
