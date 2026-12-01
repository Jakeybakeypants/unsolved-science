from fractions import Fraction

# Synthetic post-test mastery counts, grouped by baseline proficiency.
# Each pair is (number reaching mastery, number assessed).
cohorts = {
    'Higher baseline': {'design': (72, 90), 'comparison': (9, 10)},
    'Lower baseline': {'design': (2, 10), 'comparison': (27, 90)},
}


def risk_difference(design, comparison):
    return Fraction(*design) - Fraction(*comparison)


def totals(arm):
    counts = [cohort[arm] for cohort in cohorts.values()]
    return tuple(map(sum, zip(*counts)))


pooled = risk_difference(totals('design'), totals('comparison'))
within = {
    name: risk_difference(cohort['design'], cohort['comparison'])
    for name, cohort in cohorts.items()
}
# The target gives each stratum its share of the full study cohort.
weights = {
    name: sum(count[1] for count in cohort.values())
    for name, cohort in cohorts.items()
}
standardized = sum(
    Fraction(weights[name], sum(weights.values())) * effect
    for name, effect in within.items()
)

assert pooled == Fraction(38, 100)
assert all(effect == Fraction(-1, 10) for effect in within.values())
assert standardized == Fraction(-1, 10)

print(f'Pooled mastery: {totals("design")[0]}/100 vs {totals("comparison")[0]}/100')
print(f'Pooled difference: {float(100 * pooled):+.1f} percentage points')
for name, effect in within.items():
    print(f'{name}: {float(100 * effect):+.1f} percentage points')
print(f'Baseline-standardized difference: {float(100 * standardized):+.1f} percentage points')
print(f'Difference between reported estimates: {float(100 * (pooled - standardized)):.1f} percentage points')
