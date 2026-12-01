from collections import Counter
from fractions import Fraction

# Synthetic AI-literacy assessment: each row is (instruction, observed pass).
rows = [(1, 1)] * 30 + [(1, 0)] * 20 + [(0, 1)] * 20 + [(0, 0)] * 30
n = len(rows)
counts = Counter(rows)
n1 = sum(t for t, y in rows)
n0 = n - n1
contrast = Fraction(counts[1, 1], n1) - Fraction(counts[0, 1], n0)


def complete(missing_y1, missing_y0):
    # Each row keeps its original assignment and gains both potential outcomes.
    return [(t, missing_y0 if t else y, y if t else missing_y1) for t, y in rows]


def observed(world):
    return [(t, y1 if t else y0) for t, y0, y1 in world]


def effect(world):
    return Fraction(sum(y1 - y0 for t, y0, y1 in world), len(world))


low = complete(0, 1)
high = complete(1, 0)
assert observed(low) == rows == observed(high)

# Enumerate all possible totals for the two unobserved binary margins.
# Every pair of totals is attainable by choosing that many ones in each group.
possible = {
    Fraction(counts[1, 1] + u1 - counts[0, 1] - u0, n)
    for u1 in range(n0 + 1)
    for u0 in range(n1 + 1)
}
assert contrast == Fraction(1, 5)
assert effect(low) == min(possible) == Fraction(-2, 5)
assert effect(high) == max(possible) == Fraction(3, 5)
assert len(possible) == 101
print(f'Identical records in both worlds: {n} of {n}')
print(f'Exact observed pass-rate difference: {contrast}')
print(f'Exact causal effect in world A: {effect(low)}')
print(f'Exact causal effect in world B: {effect(high)}')
print(f'Sharp attainable effect range: [{min(possible)}, {max(possible)}], with {len(possible)} distinct values')
