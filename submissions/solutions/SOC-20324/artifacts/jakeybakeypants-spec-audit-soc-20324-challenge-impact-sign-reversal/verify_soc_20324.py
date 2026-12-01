from math import comb

# Synthetic university outcomes: (initiative participation, observed success).
observed = [(1, 1)] * 40 + [(1, 0)] * 10 + [(0, 1)] * 10 + [(0, 0)] * 40


def complete(rows, world):
    result = []
    for a, y in rows:
        if world == 'benefit':
            missing = 1 - a
        elif world == 'harm':
            missing = a
        else:
            missing = y
        y0, y1 = (missing, y) if a else (y, missing)
        result.append((a, y0, y1))
    return result


n = len(observed)
nt = sum(a for a, y in observed)
s = sum(y for a, y in observed)
q = sum(a * y for a, y in observed)
association = q / nt - (s - q) / (n - nt)
accuracy = sum(a == y for a, y in observed) / n
# Two-sided Fisher exact test, summing tables no more likely than observed.
weights = [comb(s, k) * comb(n - s, nt - k)
           for k in range(max(0, nt - (n - s)), min(nt, s) + 1)]
observed_weight = comb(s, q) * comb(n - s, nt - q)
p = sum(w for w in weights if w <= observed_weight) / comb(n, nt)
print(f'Observed success: {q}/{nt} versus {s-q}/{n-nt}')
print(f'Observed risk difference: {association:+.0%}; prediction accuracy: {accuracy:.0%}; Fisher p: {p:.3g}')
assert abs(association - 0.6) < 1e-12 and p < 1e-8

for world, expected in [('benefit', 80), ('no effect', 0), ('harm', -20)]:
    full = complete(observed, world)
    reconstructed = [(a, y1 if a else y0) for a, y0, y1 in full]
    assert reconstructed == observed
    effect_count = sum(y1 - y0 for a, y0, y1 in full)
    assert effect_count == expected
    print(f'{world}: identical observed records, true cohort average effect {effect_count/n:+.0%}')

# Each missing binary potential outcome can independently attain its endpoint.
lo = sum(y - 1 if a else -y for a, y in observed) / n
hi = sum(y if a else 1 - y for a, y in observed) / n
assert (lo, hi) == (-0.2, 0.8)
print(f'Sharp bounds without assignment assumptions: [{lo:+.0%}, {hi:+.0%}]')
