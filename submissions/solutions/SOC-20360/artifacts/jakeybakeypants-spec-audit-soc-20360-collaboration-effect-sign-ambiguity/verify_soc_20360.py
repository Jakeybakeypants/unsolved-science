from collections import Counter
from fractions import Fraction

# A concrete interpretation of the catalog title for this synthetic audit.
# Mode 1 pairs personality and social psychology teams for cooperation.
# Mode 0 has teams work independently. The outcome is replication success.
# Each row gives a count, an observed mode, and an observed outcome.
observed_groups = [(40, 1, 1), (10, 1, 0), (20, 0, 1), (30, 0, 0)]


def observed_table(units):
    return Counter((mode, (y0, y1)[mode]) for mode, y0, y1 in units)


def causal_effect(units):
    return Fraction(sum(y1 - y0 for _, y0, y1 in units), len(units))


pro_cooperation = []
anti_cooperation = []
for count, mode, result in observed_groups:
    # Complete the unobserved potential outcomes in two different ways.
    positive = (mode, 0, result) if mode else (mode, result, 1)
    negative = (mode, 1, result) if mode else (mode, result, 0)
    pro_cooperation.extend([positive] * count)
    anti_cooperation.extend([negative] * count)

positive_table = observed_table(pro_cooperation)
negative_table = observed_table(anti_cooperation)
assert positive_table == negative_table
cooperation_rate = Fraction(positive_table[1, 1], 50)
independent_rate = Fraction(positive_table[0, 1], 50)
observed_gap = cooperation_rate - independent_rate
upper = causal_effect(pro_cooperation)
lower = causal_effect(anti_cooperation)
assert (observed_gap, lower, upper) == (Fraction(2, 5), Fraction(-3, 10), Fraction(7, 10))
print(f'Identical observed tables in both worlds: {sorted(positive_table.items())}')
print(f'Observed success: cooperation {cooperation_rate:.0%}, independent work {independent_rate:.0%}')
print(f'Observed difference: {100 * observed_gap:+.0f} percentage points')
print(f'Compatible causal effects: {100 * lower:+.0f} and {100 * upper:+.0f} percentage points')
print(f'Any score computed only from the observed table ties across a {100 * (upper - lower):.0f}-point causal difference.')
