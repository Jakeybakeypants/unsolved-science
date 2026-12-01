from collections import defaultdict
from fractions import Fraction
from itertools import product


def distribution(model, randomized_step=False):
    cells = defaultdict(Fraction)
    for adoption, step_noise, outcome_noise, assignment in product((0, 1), repeat=4):
        weight = (
            Fraction(1, 4)
            * Fraction(1 if step_noise else 4, 5)
            * Fraction(1 if outcome_noise else 9, 10)
        )
        natural_step = adoption ^ step_noise
        step = assignment if randomized_step else natural_step
        outcome_input = step if model == 'mediated' else natural_step
        outcome = outcome_input ^ outcome_noise
        cells[adoption, step, outcome] += weight
    assert sum(cells.values()) == 1
    return dict(cells)


def outcome_rate(cells, axis, value):
    denominator = sum(p for cell, p in cells.items() if cell[axis] == value)
    numerator = sum(p for cell, p in cells.items() if cell[axis] == value and cell[2] == 1)
    return numerator / denominator


mediated = distribution('mediated')
bypass = distribution('bypass')
assert mediated == bypass
assert len(mediated) == 8 and min(mediated.values()) > 0
adoption_effect = outcome_rate(mediated, 0, 1) - outcome_rate(mediated, 0, 0)
assert adoption_effect == Fraction(12, 25)
print('All eight observed trial probabilities match exactly.')
print(f'Adoption effect on outcome in both models: {adoption_effect}')
for model, expected in [('mediated', Fraction(4, 5)), ('bypass', Fraction(0))]:
    intervention = distribution(model, randomized_step=True)
    effect = outcome_rate(intervention, 1, 1) - outcome_rate(intervention, 1, 0)
    assert effect == expected
    print(f'Effect of independently setting the process step in the {model} model: {effect}')
