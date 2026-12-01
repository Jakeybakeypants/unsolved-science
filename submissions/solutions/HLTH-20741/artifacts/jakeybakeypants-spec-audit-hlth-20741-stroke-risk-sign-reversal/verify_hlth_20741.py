from fractions import Fraction as F


def observed_table(strata):
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, treatment_probability, untreated_risk, treated_risk in strata:
        for a, exposure_probability, risk in (
            (0, 1 - treatment_probability, untreated_risk),
            (1, treatment_probability, treated_risk),
        ):
            table[a, 0] += weight * exposure_probability * (1 - risk)
            table[a, 1] += weight * exposure_probability * risk
    return table


def causal_risk_difference(strata):
    return sum(weight * (treated - untreated)
               for weight, _, untreated, treated in strata)


randomized = [(F(1), F(1, 2), F(4, 100), F(9, 100))]
confounded = [
    (F(1, 2), F(1, 5), F(2, 100), F(1, 100)),
    (F(1, 2), F(4, 5), F(12, 100), F(11, 100)),
]
table = observed_table(randomized)
assert table == observed_table(confounded)
observed_risks = [table[a, 1] / (table[a, 0] + table[a, 1]) for a in (0, 1)]
assert observed_risks == [F(4, 100), F(9, 100)]
assert causal_risk_difference(randomized) == F(5, 100)
assert causal_risk_difference(confounded) == -F(1, 100)
print('Identical observed counts per 2000 people (exposure, stroke):')
for key, probability in sorted(table.items()):
    print(f'  {key}: {probability * 2000}')
print(f'Observed risks: {float(observed_risks[0]):.0%} untreated, {float(observed_risks[1]):.0%} treated')
print(f'Observed risk ratio in both worlds: {float(observed_risks[1] / observed_risks[0]):.2f}')
for name, strata in [('Randomized', randomized), ('Confounded', confounded)]:
    difference = causal_risk_difference(strata)
    print(f'{name} causal risk difference: {float(100 * difference):+.1f} percentage points')
