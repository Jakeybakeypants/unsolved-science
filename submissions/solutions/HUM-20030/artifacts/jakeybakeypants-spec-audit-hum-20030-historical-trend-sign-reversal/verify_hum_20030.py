from fractions import Fraction

# Synthetic corpus counts: publications with a coded viewpoint, total publications.
periods = {
    'early': {'journal A': (8, 10), 'journal B': (18, 90)},
    'late': {'journal A': (63, 90), 'journal B': (1, 10)},
}


def pooled(counts):
    return Fraction(sum(yes for yes, total in counts.values()),
                    sum(total for yes, total in counts.values()))


assert periods['early'].keys() == periods['late'].keys()
early, late = periods['early'], periods['late']
weights = {journal: Fraction(yes_total[1] + late[journal][1], 200)
           for journal, yes_total in early.items()}
assert sum(weights.values()) == 1
rates = {period: {journal: Fraction(*counts) for journal, counts in data.items()}
         for period, data in periods.items()}
standardized = {period: sum(weights[journal] * value
                            for journal, value in journal_rates.items())
                for period, journal_rates in rates.items()}
pooled_change = pooled(late) - pooled(early)
standardized_change = standardized['late'] - standardized['early']
assert pooled_change == Fraction(38, 100)
assert standardized_change == Fraction(-10, 100)
for journal in weights:
    change = rates['late'][journal] - rates['early'][journal]
    assert change == Fraction(-10, 100)
    print(f'{journal}: {rates["early"][journal]:.0%} to {rates["late"][journal]:.0%}, {float(100 * change):+.0f} percentage points')
print(f'Pooled: {pooled(early):.0%} to {pooled(late):.0%}, {float(100 * pooled_change):+.0f} percentage points')
print(f'Fixed journal mix: {standardized["early"]:.0%} to {standardized["late"]:.0%}, {float(100 * standardized_change):+.0f} percentage points')
print('Both calculations reproduce exactly from the same synthetic corpus. The reported trend changes sign with the estimand.')
