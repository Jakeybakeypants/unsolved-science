from fractions import Fraction

# Synthetic project counts: completed a milestone within two years, total.
portfolios = {
    'US': {'basic': (9, 10), 'translational': (20, 100)},
    'EU': {'basic': (80, 100), 'translational': (1, 10)},
}


def observed_rate(counts):
    return Fraction(sum(done for done, _ in counts.values()),
                    sum(total for _, total in counts.values()))


def standardized_rate(counts, weights):
    return sum(weights[area] * Fraction(*counts[area]) for area in weights)


us, eu = portfolios['US'], portfolios['EU']
for area in us:
    gap = Fraction(*us[area]) - Fraction(*eu[area])
    assert gap == Fraction(1, 10)
    print(f'{area}: US minus EU = {100 * float(gap):+.2f} percentage points')

weights = {'basic': Fraction(1, 2), 'translational': Fraction(1, 2)}
observed_us, observed_eu = observed_rate(us), observed_rate(eu)
standardized_us = standardized_rate(us, weights)
standardized_eu = standardized_rate(eu, weights)
assert observed_us - observed_eu == Fraction(-26, 55)
assert standardized_us - standardized_eu == Fraction(1, 10)

for label, us_rate, eu_rate in (
    ('Each portfolio weighted by its own project mix', observed_us, observed_eu),
    ('Both portfolios weighted equally across research areas', standardized_us, standardized_eu),
):
    print(f'{label}: US {float(us_rate):.2%}, EU {float(eu_rate):.2%}; '
          f'US minus EU = {100 * float(us_rate - eu_rate):+.2f} percentage points')

print('The inferred leader reverses when only the aggregation rule changes.')
