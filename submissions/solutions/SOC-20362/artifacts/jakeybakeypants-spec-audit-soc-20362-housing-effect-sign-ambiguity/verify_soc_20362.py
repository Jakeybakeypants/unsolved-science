from collections import Counter
from math import comb

# Illustrative End Homelessness evaluation, not data from the cited paper.
# A is program enrollment; Y is stable housing at 12 months.
observed = [(1, 1)] * 80 + [(1, 0)] * 20 + [(0, 1)] * 40 + [(0, 0)] * 60


def complete(rows, favorable):
    # Each completed row contains A, Y(0), Y(1).
    return [(a, y if a == 0 else 1 - favorable,
             y if a == 1 else favorable) for a, y in rows]


def project(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]


def effect_numerator(world):
    return sum(y1 - y0 for a, y0, y1 in world)


counts = Counter(observed)
n = len(observed)
treated = sum(a for a, y in observed)
successes = sum(y for a, y in observed)
observed_rd = counts[1, 1] / treated - counts[0, 1] / (n - treated)

# Exact two-sided Fisher test of observed association, not causation.
def weight(x):
    return comb(successes, x) * comb(n - successes, treated - x)


support = range(max(0, treated - (n - successes)), min(treated, successes) + 1)
observed_weight = weight(counts[1, 1])
p = sum(weight(x) for x in support if weight(x) <= observed_weight) / comb(n, treated)

harm = complete(observed, 0)
benefit = complete(observed, 1)
assert project(harm) == project(benefit) == observed
lo, hi = effect_numerator(harm), effect_numerator(benefit)
assert (lo, hi, n) == (-60, 140, 200)
assert observed_rd > 0 and p < 0.000001 and lo < 0 < hi
print(f'Identical observed records: enrolled 80/100 housed; unenrolled 40/100 housed')
print(f'Observed difference: {100 * observed_rd:+.1f} percentage points; Fisher p = {p:.3g}')
print(f'True average causal effect in harm world: {100 * lo / n:+.1f} percentage points')
print(f'True average causal effect in benefit world: {100 * hi / n:+.1f} percentage points')
print('These are sharp bounds: each missing binary potential outcome is set to the endpoint that minimizes or maximizes the effect.')
