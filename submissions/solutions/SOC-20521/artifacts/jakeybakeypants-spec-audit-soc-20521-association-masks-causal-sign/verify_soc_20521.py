from collections import Counter
from fractions import Fraction

# Each row is (observed treatment, outcome under control,
# outcome under treatment, number of ventures).
benefit = [(0, 0, 0, 20), (0, 0, 1, 60), (0, 1, 1, 20),
           (1, 0, 0, 20), (1, 0, 1, 60), (1, 1, 1, 20)]
harm = [(0, 0, 0, 80), (0, 1, 0, 20),
        (1, 1, 0, 20), (1, 1, 1, 80)]


def observed(rows):
    counts = Counter()
    for treatment, y0, y1, n in rows:
        counts[treatment, y1 if treatment else y0] += n
    return tuple(counts[t, y] for t in (0, 1) for y in (0, 1))


def causal_effect(rows):
    return Fraction(sum(n * (y1 - y0) for t, y0, y1, n in rows),
                    sum(n for t, y0, y1, n in rows))


table = observed(benefit)
assert table == observed(harm) == (80, 20, 20, 80)
c0, c1, t0, t1 = table
association = Fraction(t1, t0 + t1) - Fraction(c1, c0 + c1)
positive, negative = causal_effect(benefit), causal_effect(harm)
assert association == positive == Fraction(3, 5)
assert negative == Fraction(-1, 5)

# Enumerate counts of successes among the missing potential outcomes.
# Every pair is feasible: each venture has one missing binary outcome.
n = sum(table)
possible_numerators = {t1 + missing_y1 - c1 - missing_y0
                       for missing_y1 in range(c0 + c1 + 1)
                       for missing_y0 in range(t0 + t1 + 1)}
lower = Fraction(min(possible_numerators), n)
upper = Fraction(max(possible_numerators), n)
assert (lower, upper) == (Fraction(-1, 5), Fraction(4, 5))
print(f'Identical observed counts: control={table[:2]}, treated={table[2:]} (failure, success)')
print(f'Observed success-rate gap in both worlds: {association:+.0%}')
print(f'True average causal effects: {positive:+.0%} and {negative:+.0%}')
print(f'Sharp causal-effect bounds given only the observed table: [{lower:+.0%}, {upper:+.0%}]')
