from fractions import Fraction
from itertools import product

# Each row contains intervention assignment and observed binary outcome.
observed = [(1, 1)] * 3 + [(1, 0)] + [(0, 1)] + [(0, 0)] * 3
scores = {}
for arm in (0, 1):
    outcomes = [outcome for assignment, outcome in observed if assignment == arm]
    scores[arm] = Fraction(sum(outcomes), len(outcomes))
contrast = scores[1] - scores[0]
assert contrast == Fraction(1, 2)

effects = {}
for missing_outcomes in product((0, 1), repeat=len(observed)):
    potential_outcomes = [
        (missing, outcome) if assignment else (outcome, missing)
        for (assignment, outcome), missing in zip(observed, missing_outcomes)
    ]
    reconstructed = [
        (assignment, pair[assignment])
        for (assignment, _), pair in zip(observed, potential_outcomes)
    ]
    assert reconstructed == observed
    effect = Fraction(sum(y1 - y0 for y0, y1 in potential_outcomes), len(observed))
    effects[effect] = potential_outcomes

lower, upper = min(effects), max(effects)
assert (lower, upper) == (Fraction(-1, 4), Fraction(3, 4))
print(f'Observed exact contrast: {scores[1]} - {scores[0]} = {contrast}')
print(f'All {2 ** len(observed)} completions reproduce every observed row.')
print(f'Sharp bounds on the finite-cohort causal effect: [{lower}, {upper}]')
for effect in (lower, upper):
    print(f'Causal effect {effect}, potential outcome pairs: {effects[effect]}')
