from collections import Counter
from fractions import Fraction
from itertools import product


def enumerate_world(confounded):
    observed = Counter()
    intervention_successes = [0, 0]
    total = 0
    for readiness, assignment_draw, outcome_draw in product(range(2), range(4), range(16)):
        total += 1
        if confounded:
            attended = int(assignment_draw < (1, 3)[readiness])
            thresholds = ((4, 2), (16, 14))[readiness]
        else:
            attended = int(assignment_draw < 2)
            thresholds = (7, 11)
        potential_promotions = tuple(int(outcome_draw < threshold) for threshold in thresholds)
        observed[attended, potential_promotions[attended]] += 1
        for treatment in (0, 1):
            intervention_successes[treatment] += potential_promotions[treatment]
    rates = tuple(Fraction(count, total) for count in intervention_successes)
    return observed, rates


randomized_table, randomized_rates = enumerate_world(False)
confounded_table, confounded_rates = enumerate_world(True)
assert randomized_table == confounded_table
assert randomized_table == {(0, 0): 36, (0, 1): 28, (1, 0): 20, (1, 1): 44}
observed_rates = tuple(Fraction(randomized_table[a, 1], sum(randomized_table[a, y] for y in (0, 1))) for a in (0, 1))
observed_gap = observed_rates[1] - observed_rates[0]
brier = sum(count * (observed_rates[a] - y) ** 2 for (a, y), count in randomized_table.items()) / sum(randomized_table.values())
effects = tuple(rates[1] - rates[0] for rates in (randomized_rates, confounded_rates))
assert observed_gap == Fraction(1, 4)
assert brier == Fraction(59, 256)
assert effects == (Fraction(1, 4), Fraction(-1, 8))
print('Exact joint counts in both worlds, rows attendance 0 and 1, columns promotion 0 and 1:')
for a in (0, 1):
    print([randomized_table[a, y] for y in (0, 1)])
print('Observed promotion risks without and with attendance:', *map(str, observed_rates))
print('Observed promotion gap:', f'{float(observed_gap):+.1%}')
print('Optimal population Brier loss using attendance:', brier, 'in both worlds')
for name, rates, effect in zip(('Randomized attendance', 'Confounded attendance'), (randomized_rates, confounded_rates), effects):
    print(name, '| promotion risks under assigned nonattendance and attendance:', *map(str, rates), '| causal effect:', f'{float(effect):+.1%}')
