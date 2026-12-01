from fractions import Fraction
from statistics import mean

masses = (55, 65, 75, 85, 95)
counts_a = (35, 30, 20, 10, 5)
counts_b = counts_a[::-1]

def cohort(slope, counts):
    return {
        mass: [1400 + slope * (mass - 75) + offset
               for _ in range(count) for offset in (-20, 20)]
        for mass, count in zip(masses, counts)
    }

a = cohort(3, counts_a)
b = cohort(6, counts_b)
assert a.keys() == b.keys()
contrast = {mass: mean(a[mass]) - mean(b[mass]) for mass in masses}

def standardized(reference):
    return Fraction(sum(len(reference[m]) * contrast[m] for m in masses),
                    sum(len(reference[m]) for m in masses))

pooled = {mass: a[mass] + b[mass] for mass in masses}
raw = mean(y for group in a.values() for y in group) - mean(y for group in b.values() for y in group)
adj_a = standardized(a)
adj_b = standardized(b)
adj_pooled = standardized(pooled)
assert raw == -72
assert (adj_a, adj_b, adj_pooled) == (24, -24, 0)
print(f'Common body-mass strata in kg: {masses}')
print(f'Fixed within-stratum A minus B contrasts in mL: {tuple(contrast.values())}')
print(f'Raw A minus B in mL: {raw}')
print(f'Standardized to cohort A body-mass distribution in mL: {adj_a}')
print(f'Standardized to cohort B body-mass distribution in mL: {adj_b}')
print(f'Standardized to pooled body-mass distribution in mL: {adj_pooled}')
print(f'Changing only the reference population shifts the adjusted contrast by {adj_a - adj_b} mL and reverses its sign.')
