from fractions import Fraction
from math import comb


def observed_rows(world):
    return tuple((a, y1 if a else y0) for a, y0, y1 in world)


def average_effect(world):
    return Fraction(sum(y1 - y0 for a, y0, y1 in world), len(world))


# Synthetic strategic-management study: a is grand-challenge participation;
# y is documented use of the project output by an external organization.
rows = ((1, 1),) * 40 + ((1, 0),) * 10 + ((0, 1),) * 10 + ((0, 0),) * 40

# Complete only the missing potential outcomes, keeping every record fixed.
upper_world = tuple((a, 0, y) if a else (a, y, 1) for a, y in rows)
lower_world = tuple((a, 1, y) if a else (a, y, 0) for a, y in rows)
assert observed_rows(upper_world) == observed_rows(lower_world) == rows

rates = {g: Fraction(sum(y for a, y in rows if a == g), sum(a == g for a, y in rows)) for g in (0, 1)}
gap = rates[1] - rates[0]
assert gap == Fraction(3, 5)

# Fisher's two-sided exact association test for these fixed margins.
weights = [comb(50, k) * comb(50, 50 - k) for k in range(51)]
p_value = Fraction(sum(w for w in weights if w <= weights[40]), comb(100, 50))
assert p_value < Fraction(1, 1000000)

# For each row, bound its effect across both binary values of the missing
# outcome. With no cross-unit restrictions the endpoint sums are attainable.
bounds = [(y - 1, y) if a else (-y, 1 - y) for a, y in rows]
lower = Fraction(sum(lo for lo, hi in bounds), len(rows))
upper = Fraction(sum(hi for lo, hi in bounds), len(rows))
assert average_effect(lower_world) == lower == Fraction(-1, 5)
assert average_effect(upper_world) == upper == Fraction(4, 5)

print('Observed rows are identical in both worlds: 100 of 100')
print(f'Observed uptake: participants {float(rates[1]):.0%}, nonparticipants {float(rates[0]):.0%}')
print(f'Observed gap: {100 * float(gap):+.0f} percentage points; Fisher association p = {float(p_value):.3g}')
print(f'Sharp causal bounds without assignment assumptions: [{100 * float(lower):+.0f}, {100 * float(upper):+.0f}] percentage points')
print('Both endpoints are attained with exactly the same data and screening statistics.')
