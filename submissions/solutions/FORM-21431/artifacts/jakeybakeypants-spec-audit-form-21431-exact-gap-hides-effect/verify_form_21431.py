from fractions import Fraction

# Each row records the assigned policy and the observed binary outcome.
observed = [(1, 1)] * 35 + [(1, 0)] * 15 + [(0, 1)] * 15 + [(0, 0)] * 35
n = len(observed)


def complete_world(maximize):
    # Each completed row contains assignment, outcome under control, outcome under FTA.
    return [(a, 1 - maximize if a else y, y if a else maximize) for a, y in observed]


def project(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]


def effect(world):
    return Fraction(sum(y1 - y0 for a, y0, y1 in world), n)


treated = [y for a, y in observed if a == 1]
control = [y for a, y in observed if a == 0]
gap = Fraction(sum(treated), len(treated)) - Fraction(sum(control), len(control))
low_world = complete_world(0)
high_world = complete_world(1)
assert project(low_world) == project(high_world) == observed
# Each missing binary outcome can vary independently under the stated assumptions.
# Thus every pair of missing success counts in these ranges is feasible.
base = sum(treated) - sum(control)
identified_set = {Fraction(base + missing_y1 - missing_y0, n)
                  for missing_y1 in range(len(control) + 1)
                  for missing_y0 in range(len(treated) + 1)}
lo, hi = min(identified_set), max(identified_set)
assert (gap, lo, hi) == (Fraction(2, 5), Fraction(-3, 10), Fraction(7, 10))
assert effect(low_world) == lo and effect(high_world) == hi
print(f'Identical observed policy records in both worlds: {n}')
print(f'Exact observed success-rate gap: {gap}')
print(f'Exact average causal effect in the two worlds: {lo} versus {hi}')
print(f'Sharp bounds without an assignment assumption: [{lo}, {hi}]')
