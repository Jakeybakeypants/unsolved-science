from fractions import Fraction as F
from random import Random

# Synthetic binary outcome: 80% success with therapy, 60% without.
rows = [(1, 1)] * 400 + [(1, 0)] * 100
rows += [(0, 1)] * 300 + [(0, 0)] * 200
Random(20409).shuffle(rows)


def brier(probabilities):
    return sum((probabilities[a] - y) ** 2 for a, y in rows) / len(rows)


def world(missing_y0, missing_y1):
    return [(a, y if a == 0 else missing_y0,
             y if a == 1 else missing_y1) for a, y in rows]


def observe(population):
    return [(a, y1 if a else y0) for a, y0, y1 in population]


def average_effect(population):
    return F(sum(y1 - y0 for _, y0, y1 in population), len(population))


baseline = brier({0: F(7, 10), 1: F(7, 10)})
candidate = brier({0: F(3, 5), 1: F(4, 5)})
benefit = world(0, 1)
harm = world(1, 0)
assert observe(benefit) == observe(harm) == rows
assert baseline == F(21, 100) and candidate == F(1, 5)
assert average_effect(benefit) == F(3, 5)
assert average_effect(harm) == -F(2, 5)
print(f'Identical observed records in both worlds: {len(rows)}')
print(f'Brier loss in both worlds: baseline={float(baseline):.3f}, candidate={float(candidate):.3f}, improvement={float(baseline - candidate):.3f}')
print(f'True average therapy effect on success: {float(average_effect(benefit)):+.0%} versus {float(average_effect(harm)):+.0%} (percentage points)')
print('The observable baseline win is identical even when the true effect reverses sign.')
