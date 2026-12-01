from fractions import Fraction
from itertools import product


def distribution(model, intervention=None):
    counts = [[0, 0], [0, 0]]
    for context, draw in product(range(2), range(4)):
        if model == 'causal':
            observed_regime = context
            regime = observed_regime if intervention is None else intervention
            outcome = regime if draw < 3 else 1 - regime
        else:
            observed_regime = context if draw < 3 else 1 - context
            regime = observed_regime if intervention is None else intervention
            outcome = context
        counts[regime][outcome] += 1
    return counts


def observed_difference(table):
    return Fraction(table[1][1], sum(table[1])) - Fraction(table[0][1], sum(table[0]))


def intervention_effect(model):
    risks = [Fraction(sum(row[1] for row in distribution(model, regime)), 8) for regime in range(2)]
    return risks[1] - risks[0]


causal_table = distribution('causal')
confounded_table = distribution('confounded')
association = observed_difference(causal_table)
causal_effect = intervention_effect('causal')
confounded_effect = intervention_effect('confounded')
assert causal_table == confounded_table == [[3, 1], [1, 3]]
assert association == observed_difference(confounded_table) == Fraction(1, 2)
assert causal_effect == Fraction(1, 2) and confounded_effect == 0
print(f'Identical observational counts out of eight in each model: {causal_table}')
print(f'Observed risk difference in each model: {float(association):+.0%} (50 percentage points)')
print(f'Intervention effect in causal model: {causal_effect}')
print(f'Intervention effect in confounded model: {confounded_effect}')
print('The full joint observational distribution is identical, so observational fit alone cannot distinguish these effects.')
