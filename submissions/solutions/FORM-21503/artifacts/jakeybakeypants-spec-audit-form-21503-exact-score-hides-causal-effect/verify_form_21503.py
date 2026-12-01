from fractions import Fraction
from itertools import product

# Synthetic educational benchmark: group, observed pass indicator.
records = ((1, 1), (1, 1), (1, 1), (1, 0),
           (0, 1), (0, 0), (0, 0), (0, 0))

def pass_rate(group):
    outcomes = [passed for assigned, passed in records if assigned == group]
    return Fraction(sum(outcomes), len(outcomes))

def potential_outcomes(missing):
    return tuple((other, passed) if assigned else (passed, other)
                 for (assigned, passed), other in zip(records, missing))

def observe(world):
    return tuple((assigned, pair[assigned])
                 for (assigned, _), pair in zip(records, world))

def average_effect(world):
    return Fraction(sum(y1 - y0 for y0, y1 in world), len(world))

effects = {}
for missing in product((0, 1), repeat=len(records)):
    world = potential_outcomes(missing)
    assert observe(world) == records
    effects.setdefault(average_effect(world), world)

score = pass_rate(1) - pass_rate(0)
low, high = min(effects), max(effects)
assert score == Fraction(1, 2)
assert (low, high, len(effects)) == (Fraction(-1, 4), Fraction(3, 4), 9)
print(f'Observed pass rates: curriculum={pass_rate(1)}, comparison={pass_rate(0)}')
print(f'Exact observed pass-rate advantage in all {2 ** len(records)} completions: {score}')
print(f'{len(effects)} compatible average causal effects, from {low} to {high}')
print(f'World with effect {low}, pairs (Y0, Y1): {effects[low]}')
print(f'World with effect {high}, pairs (Y0, Y1): {effects[high]}')
print('Both worlds reproduce every observed record but imply opposite effects.')
