from collections import Counter
from fractions import Fraction

# Synthetic systems: (policy exposure, observed compliance).
records = [(1, 1)] * 40 + [(1, 0)] * 10 + [(0, 1)] * 30 + [(0, 0)] * 20


def make_world(missing_y0, missing_y1):
    return [(a, missing_y0 if a else y, y if a else missing_y1)
            for a, y in records]


def observed(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]


def effect(world):
    return Fraction(sum(y1 - y0 for _, y0, y1 in world), len(world))


negative = make_world(1, 0)
positive = make_world(0, 1)
assert observed(negative) == observed(positive) == records
cells = Counter(records)
rates = {a: Fraction(cells[a, 1], cells[a, 0] + cells[a, 1]) for a in (0, 1)}
gap = rates[1] - rates[0]
lo, hi = effect(negative), effect(positive)

# Enumerate all possible totals of the two groups' missing binary outcomes.
n_exposed = sum(a for a, _ in records)
n_unexposed = len(records) - n_exposed
possible = {Fraction(cells[1, 1] + missing_y1 - cells[0, 1] - missing_y0, len(records))
            for missing_y0 in range(n_exposed + 1)
            for missing_y1 in range(n_unexposed + 1)}
assert gap == Fraction(1, 5)
assert lo == min(possible) == Fraction(-2, 5)
assert hi == max(possible) == Fraction(3, 5)
assert len(possible) == 101 and 0 in possible
print('Both worlds reproduce all 100 observed records exactly.')
print(f'Observed compliance: exposed={rates[1]}, unexposed={rates[0]}, gap={gap}')
print(f'Exact causal effect in world A: {lo} ({lo * 100} percentage points)')
print(f'Exact causal effect in world B: {hi} ({hi * 100} percentage points)')
print(f'Sharp bounds without identifying assumptions: [{lo}, {hi}]; {len(possible)} attainable values')
