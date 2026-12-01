from fractions import Fraction as F

LOW_PRICE, HIGH_PRICE = 10, 30


def calculate(strata):
    # Each row gives stratum mass, policy adoption probability,
    # and high-price probabilities under the two policy regimes.
    observed = {(t, y): F(0) for t in (0, 1) for y in (LOW_PRICE, HIGH_PRICE)}
    intervention_means = [F(0), F(0)]
    for mass, adoption, p0, p1 in strata:
        for t, assignment, high in ((0, 1 - adoption, p0), (1, adoption, p1)):
            observed[t, LOW_PRICE] += mass * assignment * (1 - high)
            observed[t, HIGH_PRICE] += mass * assignment * high
            intervention_means[t] += mass * (LOW_PRICE * (1 - high) + HIGH_PRICE * high)
    return observed, intervention_means


random_adoption = [(F(1), F(1, 2), F(3, 5), F(2, 5))]
selective_adoption = [
    (F(1, 2), F(4, 5), F(1, 5), F(3, 10)),
    (F(1, 2), F(1, 5), F(7, 10), F(4, 5)),
]
obs_a, means_a = calculate(random_adoption)
obs_b, means_b = calculate(selective_adoption)
assert obs_a == obs_b
assert all(0 < row[1] < 1 for row in random_adoption + selective_adoption)


def conditional_mean(t):
    return sum(y * obs_a[t, y] for y in (LOW_PRICE, HIGH_PRICE)) / sum(
        obs_a[t, y] for y in (LOW_PRICE, HIGH_PRICE)
    )


contrast = conditional_mean(1) - conditional_mean(0)
effects = [means[1] - means[0] for means in (means_a, means_b)]
assert contrast == -4 and effects == [-4, 2]
assert sum(abs(obs_a[k] - obs_b[k]) for k in obs_a) == 0
for t in (0, 1):
    print(f'Policy {t}: P(policy, low price)={obs_a[t, LOW_PRICE]}, '
          f'P(policy, high price)={obs_a[t, HIGH_PRICE]}, '
          f'observed mean price={conditional_mean(t)}')
print(f'Observed price contrast in both worlds: {contrast:+d}' if contrast.denominator != 1 else f'Observed price contrast in both worlds: {int(contrast):+d}')
for label, means, effect in zip(('Random adoption', 'Selective adoption'), (means_a, means_b), effects):
    print(f'{label}: intervention means {means[0]} and {means[1]}, causal effect {int(effect):+d}')
print('Total variation distance between observable laws: 0')
print('Identical observable data support opposite causal signs; overlap holds in both worlds.')
