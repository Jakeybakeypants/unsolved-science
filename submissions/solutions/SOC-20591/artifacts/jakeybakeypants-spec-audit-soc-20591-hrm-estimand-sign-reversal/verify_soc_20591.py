from fractions import Fraction

# Each row gives a baseline retention stratum and counts of employees
# with and without the HRM system. Each count pair is (retained, total).
strata = {
    'high': {'with': (72, 90), 'without': (9, 10)},
    'low': {'with': (1, 10), 'without': (18, 90)},
}


def pooled_rate(group):
    counts = [row[group] for row in strata.values()]
    return Fraction(sum(kept for kept, total in counts),
                    sum(total for kept, total in counts))


population_size = sum(total for row in strata.values()
                      for kept, total in row.values())
pooled = pooled_rate('with') - pooled_rate('without')
standardized = Fraction(0)
for name, row in strata.items():
    contrast = Fraction(*row['with']) - Fraction(*row['without'])
    weight = Fraction(sum(total for kept, total in row.values()), population_size)
    standardized += weight * contrast
    assert contrast == Fraction(-1, 10)
    print(f'{name} baseline retention stratum: {float(100 * contrast):+.1f} percentage points')

assert pooled == Fraction(46, 100)
assert standardized == Fraction(-10, 100)
assert pooled - standardized == Fraction(56, 100)
print(f'Pooled difference: {float(100 * pooled):+.1f} percentage points')
print(f'Population-standardized difference: {float(100 * standardized):+.1f} percentage points')
print(f'Gap between reproducible estimates: {float(100 * (pooled - standardized)):.1f} percentage points')
