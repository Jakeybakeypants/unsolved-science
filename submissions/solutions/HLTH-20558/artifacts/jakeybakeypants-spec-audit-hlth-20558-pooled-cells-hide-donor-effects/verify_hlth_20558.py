from fractions import Fraction

# Synthetic paired-donor assay: each row is (positive cells, measured cells).
control = ((40, 100), (360, 900))
candidate_a = ((90, 100), (360, 900))
candidate_b = ((10, 100), (440, 900))


def pooled(rows):
    return Fraction(sum(hits for hits, n in rows), sum(n for hits, n in rows))


def donor_mean(rows):
    return sum(Fraction(hits, n) for hits, n in rows) / len(rows)


def show(label, effect):
    print(f'{label}: {float(effect * 100):+.4f} percentage points (exact fraction {effect})')


assert tuple(n for hits, n in control) == tuple(n for hits, n in candidate_a) == tuple(n for hits, n in candidate_b)
assert pooled(control) == Fraction(2, 5)
assert pooled(candidate_a) == pooled(candidate_b) == Fraction(9, 20)
assert donor_mean(control) == Fraction(2, 5)
pooled_effect = pooled(candidate_a) - pooled(control)
effect_a = donor_mean(candidate_a) - donor_mean(control)
effect_b = donor_mean(candidate_b) - donor_mean(control)
assert effect_a == Fraction(1, 4)
assert effect_b == Fraction(-19, 180)

# Enumerate every integer allocation consistent with the candidate pool.
baseline = donor_mean(control)
compatible_effects = [
    donor_mean(((x, 100), (450 - x, 900))) - baseline
    for x in range(101) if 0 <= 450 - x <= 900
]
lo, hi = min(compatible_effects), max(compatible_effects)
assert (lo, hi) == (Fraction(-3, 20), Fraction(53, 180))

print('Same pooled evidence in both worlds: control 400/1000, candidate 450/1000.')
show('Pooled contrast in both worlds', pooled_effect)
show('Equal-donor contrast in world A', effect_a)
show('Equal-donor contrast in world B', effect_b)
show('Sharp minimum equal-donor contrast', lo)
show('Sharp maximum equal-donor contrast', hi)
print('The pooled data cannot determine even the sign of the equal-donor contrast.')
