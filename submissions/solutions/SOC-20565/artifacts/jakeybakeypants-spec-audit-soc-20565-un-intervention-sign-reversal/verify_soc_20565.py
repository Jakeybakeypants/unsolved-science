from collections import Counter
from fractions import Fraction

# Each row gives treatment, outcome without treatment, outcome with treatment, and count.
# Treatment is a hypothetical UN intervention; outcome is resolution by a fixed horizon.
positive = [(0, 1, 1, 4), (0, 0, 1, 4), (0, 0, 0, 2),
            (1, 1, 1, 4), (1, 0, 1, 4), (1, 0, 0, 2)]
negative = [(0, 1, 0, 4), (0, 0, 0, 6),
            (1, 1, 1, 8), (1, 1, 0, 2)]


def measure(rows):
    observed = Counter()
    total = sum(n for a, y0, y1, n in rows)
    for a, y0, y1, n in rows:
        observed[a, y1 if a else y0] += n
    gap = (Fraction(observed[1, 1], observed[1, 1] + observed[1, 0])
           - Fraction(observed[0, 1], observed[0, 1] + observed[0, 0]))
    effect = Fraction(sum(n * (y1 - y0) for a, y0, y1, n in rows), total)
    return observed, gap, effect


a, gap_a, effect_a = measure(positive)
b, gap_b, effect_b = measure(negative)
assert a == b == {(0, 0): 6, (0, 1): 4, (1, 0): 2, (1, 1): 8}
assert gap_a == gap_b == effect_a == Fraction(2, 5)
assert effect_b == Fraction(-3, 10)
print('Identical observed joint counts (intervention, resolution):', sorted(a.items()))
print(f'Observed resolution advantage in both models: {float(100 * gap_a):+.1f} percentage points')
print(f'Population causal effect in positive model: {float(100 * effect_a):+.1f} percentage points')
print(f'Population causal effect in negative model: {float(100 * effect_b):+.1f} percentage points')
print(f'Causal effects differ by {float(100 * (effect_a - effect_b)):.1f} percentage points despite identical observable data.')
