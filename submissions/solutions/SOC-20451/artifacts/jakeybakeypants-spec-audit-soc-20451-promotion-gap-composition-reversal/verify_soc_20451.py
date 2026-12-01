from fractions import Fraction

# Each row gives eligible and promoted counts for groups A and B.
baseline = ((400, 160, 400, 80), (400, 320, 400, 240))
composition_shift = ((700, 280, 100, 10), (100, 80, 700, 350))
within_band_parity = ((700, 315, 100, 45), (100, 45, 700, 315))


def pooled_counts(rows):
    return tuple(map(sum, zip(*rows)))


def gap(row):
    eligible_a, promoted_a, eligible_b, promoted_b = row
    return Fraction(promoted_a, eligible_a) - Fraction(promoted_b, eligible_b)


def report(label, rows):
    pooled = gap(pooled_counts(rows))
    within = tuple(map(gap, rows))
    standardized = sum(within) / len(within)
    print(label)
    print(f'  Pooled gap: {float(pooled) * 100:.1f} percentage points')
    print('  Within-band gaps: ' + ', '.join(f'{float(value) * 100:.1f}' for value in within) + ' percentage points')
    print(f'  Gap at baseline band weights: {float(standardized) * 100:.1f} percentage points')
    return pooled, within, standardized


before = report('Baseline', baseline)
shift = report('Follow-up with wider gaps in both job bands', composition_shift)
parity = report('Follow-up with parity in both job bands', within_band_parity)
assert pooled_counts(composition_shift) == pooled_counts(within_band_parity) == (800, 360, 800, 360)
assert before == (Fraction(1, 5), (Fraction(1, 5),) * 2, Fraction(1, 5))
assert shift == (0, (Fraction(3, 10),) * 2, Fraction(3, 10))
assert parity == (0, (0, 0), 0)
print('Both follow-ups have identical pooled counts: 360 promotions among 800 eligible employees in each group.')
print('The pooled gap improves by 20 points in both cases. The baseline-standardized gap worsens by 10 points under the composition shift and improves by 20 points under within-band parity.')
