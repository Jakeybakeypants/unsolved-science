from fractions import Fraction

# Synthetic counts of educators meeting a hypothetical professional standard.
# Each pair contains the number meeting the standard and the number assessed.
cohorts = {
    'high-baseline': {'A': (72, 90), 'B': (9, 10)},
    'low-baseline': {'A': (1, 10), 'B': (18, 90)},
}


def pooled_rate(program):
    counts = [cohort[program] for cohort in cohorts.values()]
    return Fraction(sum(met for met, total in counts),
                    sum(total for met, total in counts))


def standardized_rate(program):
    rates = [Fraction(*cohort[program]) for cohort in cohorts.values()]
    return sum(rates) / len(rates)


for name, cohort in cohorts.items():
    difference = Fraction(*cohort['A']) - Fraction(*cohort['B'])
    assert difference == Fraction(-1, 10)
    print(f'{name}: A minus B = {100 * difference.numerator / difference.denominator:+.1f} percentage points')

pooled = pooled_rate('A') - pooled_rate('B')
standardized = standardized_rate('A') - standardized_rate('B')
assert pooled == Fraction(46, 100)
assert standardized == Fraction(-10, 100)
print(f'Pooled A minus B: {100 * float(pooled):+.1f} percentage points')
print(f'Common-weight A minus B: {100 * float(standardized):+.1f} percentage points')
print(f'Change from switching estimands: {100 * float(pooled - standardized):.1f} percentage points')
print('Both analyses are reproducible on identical records and rank the programs in opposite orders.')
