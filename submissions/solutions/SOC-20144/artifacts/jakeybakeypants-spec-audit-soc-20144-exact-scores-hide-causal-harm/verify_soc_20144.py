from collections import Counter
from fractions import Fraction
from itertools import product

# Each row records robot assignment and observed binary task success.
observations = [(1, 1)] * 3 + [(1, 0)] + [(0, 1)] + [(0, 0)] * 3


def observed_gap(rows):
    rates = []
    for arm in (0, 1):
        outcomes = [outcome for assigned, outcome in rows if assigned == arm]
        rates.append(Fraction(sum(outcomes), len(outcomes)))
    return rates[1] - rates[0]


def complete_outcomes(missing):
    return [
        (assigned, unseen, observed) if assigned else (assigned, observed, unseen)
        for (assigned, observed), unseen in zip(observations, missing, strict=True)
    ]


def average_effect(rows):
    return Fraction(sum(with_robot - without_robot for _, without_robot, with_robot in rows), len(rows))


observed_table = Counter(observations)
assert len(observed_table) == 4
possible_effects = set()
for missing in product((0, 1), repeat=len(observations)):
    rows = complete_outcomes(missing)
    reconstructed = [(assigned, with_robot if assigned else without_robot)
                     for assigned, without_robot, with_robot in rows]
    assert reconstructed == observations
    possible_effects.add(average_effect(rows))

gap = observed_gap(observations)
minimum, maximum = min(possible_effects), max(possible_effects)
assert (gap, minimum, maximum) == (Fraction(1, 2), Fraction(-1, 4), Fraction(3, 4))
print('Identical observed counts for every completion:', sorted(observed_table.items()))
print('Exact observed success-rate gap:', gap)
print('Sharp finite-sample causal effect bounds:', minimum, 'to', maximum)
print('Enumerated counterfactual completions:', 2 ** len(observations))
