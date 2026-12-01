from fractions import Fraction as F


def observed_law(strata):
    law = {}
    for offer in (0, 1):
        for funded in (0, 1):
            law[offer, funded] = sum(
                weight
                * (offer_prob if offer else 1 - offer_prob)
                * (outcomes[offer] if funded else 1 - outcomes[offer])
                for weight, offer_prob, outcomes in strata
            )
    assert sum(law.values()) == 1
    return law


def intervention_effect(strata):
    return sum(weight * (outcomes[1] - outcomes[0])
               for weight, _, outcomes in strata)


randomized = [(F(1), F(1, 2), (F(3, 8), F(1, 2)))]
selected = [
    (F(1, 2), F(1, 4), (F(1, 4), F(1, 8))),
    (F(1, 2), F(3, 4), (F(3, 4), F(5, 8))),
]
reference = observed_law(randomized)
candidate = observed_law(selected)
error = max(abs(reference[cell] - candidate[cell]) for cell in reference)
association = (reference[1, 1] / (reference[1, 0] + reference[1, 1])
               - reference[0, 1] / (reference[0, 0] + reference[0, 1]))
first = intervention_effect(randomized)
second = intervention_effect(selected)
assert error == 0
assert association == first == F(1, 8)
assert second == -F(1, 8)
assert first - second == F(1, 4)
for cell, mass in reference.items():
    print(f'P(offer={cell[0]}, funded={cell[1]}) = {mass}')
print(f'Maximum cell error under exact joint-law matching = {error}')
print(f'Observed funding rate difference in both models = {association}')
print(f'Intervention effect under random assignment = {first}')
print(f'Intervention effect under selection on latent project quality = {second}')
print(f'Gap between intervention effects = {first - second}')
