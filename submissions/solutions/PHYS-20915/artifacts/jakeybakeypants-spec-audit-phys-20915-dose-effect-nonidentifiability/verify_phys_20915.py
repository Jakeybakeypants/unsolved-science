from fractions import Fraction as F
from itertools import product


def bernoulli(value, probability):
    return probability if value else 1 - probability


cells = list(product((0, 1), repeat=2))
risks = (F(1, 8), F(3, 8))
latent_risks = (F(1, 12), F(5, 12))

# Model A assigns dose independently. Dose determines outcome risk.
causal = {(d, y): F(1, 2) * bernoulli(y, risks[d]) for d, y in cells}

# Model B uses a hidden binary risk factor U. Both doses occur in each stratum.
# Dose has no effect on the outcome once U is fixed.
confounded = {
    (d, y): sum(F(1, 2) * bernoulli(d, risks[0] if u == 0 else 1 - risks[0])
                * bernoulli(y, latent_risks[u]) for u in (0, 1))
    for d, y in cells
}
assert sum(causal.values()) == sum(confounded.values()) == 1
assert causal == confounded
assert all(mass > 0 for mass in causal.values())


def brier(joint, predictions):
    return sum(mass * (predictions[d] - y) ** 2 for (d, y), mass in joint.items())


pooled = sum(mass * y for (d, y), mass in causal.items())
baseline = brier(causal, (pooled, pooled))
score_a = brier(causal, risks)
score_b = brier(confounded, risks)
assert score_a == score_b == F(11, 64) < baseline == F(3, 16)

# An intervention sets D while leaving the latent risk distribution intact.
intervention_a = risks
intervention_b = (sum(latent_risks) / 2,) * 2
effect_a = intervention_a[1] - intervention_a[0]
effect_b = intervention_b[1] - intervention_b[0]
assert effect_a == F(1, 4) and effect_b == 0

print('Shared joint probabilities for (dose, outcome):')
for cell in cells:
    print(cell, causal[cell])
print(f'Pooled baseline Brier loss: {baseline}')
print(f'Dose-conditioned Brier loss in both models: {score_a}')
print(f'Absolute improvement in both models: {baseline - score_a}')
print(f'Interventional risk difference: model A = {effect_a}, model B = {effect_b}')
