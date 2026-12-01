from collections import Counter
from fractions import Fraction
from itertools import product


def observations(rows):
    return tuple((t, y1 if t else y0) for t, y0, y1 in rows)


def effect(rows):
    return Fraction(sum(y1 - y0 for _, y0, y1 in rows), len(rows))


pairs = ((0, 0), (0, 1), (0, 1), (1, 1))
source = tuple((t, y0, y1) for t in (0, 1) for y0, y1 in pairs)
for t in (0, 1):
    assert Counter((y0, y1) for a, y0, y1 in source if a == t) == Counter(pairs)

target_data = observations(source)
observed_gap = Fraction(sum(y for t, y in target_data if t == 1), 4) - Fraction(sum(y for t, y in target_data if t == 0), 4)
worlds = []
for missing in product((0, 1), repeat=len(target_data)):
    target = tuple((t, m, y) if t else (t, y, m) for (t, y), m in zip(target_data, missing))
    assert observations(target) == target_data
    worlds.append(target)

negative = min(worlds, key=effect)
positive = source
upper = max(worlds, key=effect)
assert positive in worlds
assert len(worlds) == 256
assert observed_gap == effect(source) == Fraction(1, 2)
assert effect(negative) == Fraction(-1, 4)
assert effect(upper) == Fraction(3, 4)
print('Exact source causal effect in both worlds:', effect(source))
print('Exact target observed counts in both worlds:', sorted(Counter(target_data).items()))
print('Exact target observed treated-minus-control gap:', observed_gap)
print('Target causal effect in positive world:', effect(positive))
print('Target causal effect in negative world:', effect(negative))
print('Sharp target causal bounds across', len(worlds), 'exactly matching completions:', effect(negative), 'to', effect(upper))