from collections import Counter
from fractions import Fraction

# A is fast-track assignment. Y(a) is adjudication within 180 days
# of filing under assignment a. Each row gives count, A, Y(0), Y(1).
observed = [(80, 0, 0), (20, 0, 1), (20, 1, 0), (80, 1, 1)]


def complete_world(upper):
    return [(n, a, y if a == 0 else 1 - upper, y if a == 1 else upper)
            for n, a, y in observed]


def measure(rows):
    table = Counter()
    effect = 0
    for n, a, y0, y1 in rows:
        table[a, (y0, y1)[a]] += n
        effect += n * (y1 - y0)
    return table, Fraction(effect, sum(table.values()))


low_table, low_effect = measure(complete_world(0))
high_table, high_effect = measure(complete_world(1))
assert low_table == high_table == Counter({(a, y): n for n, a, y in observed})
rate = {a: Fraction(low_table[a, 1], low_table[a, 0] + low_table[a, 1])
        for a in (0, 1)}
gap = rate[1] - rate[0]
assert (gap, low_effect, high_effect) == (Fraction(3, 5), Fraction(-1, 5), Fraction(4, 5))
print('Identical observed counts (assignment, timely adjudication):', sorted(low_table.items()))
print(f'Observed timely adjudication: ordinary {rate[0]:.0%}, fast track {rate[1]:.0%}')
print(f'Observed gap: {100 * gap:+.0f} percentage points')
print(f'True average causal effect, world 1: {100 * low_effect:+.0f} percentage points')
print(f'True average causal effect, world 2: {100 * high_effect:+.0f} percentage points')
print('The same observed data are compatible with opposite policy conclusions.')
