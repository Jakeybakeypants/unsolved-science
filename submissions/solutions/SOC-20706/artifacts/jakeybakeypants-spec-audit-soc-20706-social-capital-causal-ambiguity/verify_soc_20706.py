from fractions import Fraction as F
from itertools import product


cells = list(product((0, 1), repeat=2))


def observed_given_latent(value, latent):
    return F(4, 5) if value == latent else F(1, 5)


def promotion_given_exposure(exposure):
    return F(17, 25) if exposure else F(8, 25)


def bernoulli_mass(value, probability):
    return probability if value else 1 - probability


causal = {
    (x, y): F(1, 2) * bernoulli_mass(y, promotion_given_exposure(x))
    for x, y in cells
}
confounded = {
    (x, y): sum(
        F(1, 2) * observed_given_latent(x, u) * observed_given_latent(y, u)
        for u in (0, 1)
    )
    for x, y in cells
}

total_variation = sum(abs(causal[cell] - confounded[cell]) for cell in cells) / 2
observed_difference = (
    causal[1, 1] / (causal[1, 0] + causal[1, 1])
    - causal[0, 1] / (causal[0, 0] + causal[0, 1])
)
causal_intervention = {x: promotion_given_exposure(x) for x in (0, 1)}
confounded_intervention = {
    x: sum(F(1, 2) * observed_given_latent(1, u) for u in (0, 1))
    for x in (0, 1)
}
causal_effect = causal_intervention[1] - causal_intervention[0]
confounded_effect = confounded_intervention[1] - confounded_intervention[0]

assert sum(causal.values()) == sum(confounded.values()) == 1
assert total_variation == 0
assert observed_difference == causal_effect == F(9, 25)
assert confounded_effect == 0

print('X = high social capital, Y = promotion, U = latent common cause')
print('Joint probability by (X, Y), identical under both models:')
for cell in cells:
    print(f'  {cell}: {causal[cell]}')
print(f'Observational total variation distance: {total_variation}')
print(f'Observed promotion gap in both models: {float(observed_difference):.0%}')
print(f'Interventional promotion gap, causal model: {float(causal_effect):.0%}')
print(f'Interventional promotion gap, confounded model: {float(confounded_effect):.0%}')
