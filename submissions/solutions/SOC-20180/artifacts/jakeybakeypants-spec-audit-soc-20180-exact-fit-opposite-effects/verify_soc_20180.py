from fractions import Fraction as F
from itertools import product


def observed_table(strata):
    table = {(a, y): F(0) for a, y in product(range(2), repeat=2)}
    for weight, adoption, outcome_control, outcome_treated in strata:
        for a, p_a, p_y in ((0, 1 - adoption, outcome_control),
                            (1, adoption, outcome_treated)):
            table[a, 0] += weight * p_a * (1 - p_y)
            table[a, 1] += weight * p_a * p_y
    return table


def intervention_effect(strata):
    return sum(weight * (outcome_treated - outcome_control)
               for weight, _, outcome_control, outcome_treated in strata)


# A represents adoption of a project practice. Y represents project success.
# The strata in the second model represent unobserved project contexts.
unconfounded = [(F(1), F(1, 2), F(27, 100), F(73, 100))]
confounded = [
    (F(1, 2), F(1, 10), F(2, 10), F(1, 10)),
    (F(1, 2), F(9, 10), F(9, 10), F(8, 10)),
]
first = observed_table(unconfounded)
second = observed_table(confounded)
fit_error = sum(abs(first[cell] - second[cell]) for cell in first)
association = first[1, 1] / (first[1, 0] + first[1, 1]) - first[0, 1] / (first[0, 0] + first[0, 1])
effect_first = intervention_effect(unconfounded)
effect_second = intervention_effect(confounded)
assert fit_error == 0
assert association == effect_first == F(23, 50)
assert effect_second == -F(1, 10)
assert effect_first - effect_second == F(14, 25)
assert all(0 < row[1] < 1 for row in unconfounded + confounded)
print('Observed joint probabilities for (adoption, success):')
for cell, probability in sorted(first.items()):
    print(f'  {cell}: {probability}')
print(f'Exact joint-table error between models: {fit_error}')
print(f'Observed success-rate difference: {association} (+46 percentage points)')
print(f'Effect under intervention, unconfounded model: {effect_first} (+46 percentage points)')
print(f'Effect under intervention, confounded model: {effect_second} (-10 percentage points)')
print(f'Intervention-effect gap despite exact agreement: {effect_first - effect_second} (56 percentage points)')
