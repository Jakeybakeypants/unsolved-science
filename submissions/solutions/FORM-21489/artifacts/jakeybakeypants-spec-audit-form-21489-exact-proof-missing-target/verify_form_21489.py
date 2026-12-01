from collections import Counter
from fractions import Fraction
from itertools import product

# Synthetic intervention audit, not data attributed to the cited paper.
# Each row gives a unit's observed treatment and binary outcome.
observed = ((0, 0),) * 6 + ((0, 1),) * 2 + ((1, 0),) * 2 + ((1, 1),) * 6
n = len(observed)


def complete(missing):
    return tuple((t, y, z) if t == 0 else (t, z, y)
                 for (t, y), z in zip(observed, missing))


def project(world):
    return tuple((t, y1 if t else y0) for t, y0, y1 in world)


def effect(world):
    return Fraction(sum(y1 - y0 for _, y0, y1 in world), n)


low = complete(tuple(t for t, _ in observed))
high = complete(tuple(1 - t for t, _ in observed))
assert project(low) == project(high) == observed
counts = Counter(observed)
association = Fraction(counts[1, 1], 8) - Fraction(counts[0, 1], 8)

# Under consistency alone each missing binary potential outcome is free.
# Enumerate exact effect numerators before dividing by the population size.
base = sum(y if t else -y for t, y in observed)
weights = tuple(-1 if t else 1 for t, _ in observed)
hist = Counter(base + sum(z * w for z, w in zip(bits, weights))
               for bits in product((0, 1), repeat=n))
lo, hi = Fraction(min(hist), n), Fraction(max(hist), n)
negative = sum(count for delta, count in hist.items() if delta < 0)
positive = sum(count for delta, count in hist.items() if delta > 0)
assert association == Fraction(1, 2)
assert effect(low) == lo == Fraction(-1, 4)
assert effect(high) == hi == Fraction(3, 4)
assert negative == 697 and positive == 63019 and hist[0] == 1820
assert hist.total() == 2 ** n
print('Identical unit-level observed rows in both endpoint worlds:', len(observed))
print('Observed counts (control failure, control success, treatment failure, treatment success):', tuple(counts[key] for key in [(0, 0), (0, 1), (1, 0), (1, 1)]))
print('Exact observed success-rate difference:', association)
print('Sharp finite-population causal effect bounds:', lo, hi)
print('Compatible completions by causal sign, negative / zero / positive:', negative, hist[0], positive)
print('Exact positive association does not certify positive intervention impact.')
