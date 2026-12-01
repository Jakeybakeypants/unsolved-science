from fractions import Fraction as F


def observed_table(strata):
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, propensity, risk0, risk1 in strata:
        for a, pa, risk in ((0, 1 - propensity, risk0), (1, propensity, risk1)):
            table[a, 0] += weight * pa * (1 - risk)
            table[a, 1] += weight * pa * risk
    return table


def observed_risk(table, a):
    return table[a, 1] / (table[a, 0] + table[a, 1])


def intervention_risk(strata, a):
    return sum(weight * (risk1 if a else risk0) for weight, _, risk0, risk1 in strata)


# A is fever treatment and Y is death at a fixed follow-up in a synthetic ICU cohort.
# Each row is stratum weight, treatment probability, and death risks under A=0 and A=1.
randomized = [(F(1), F(1, 2), F(2, 5), F(1, 5))]
confounded = [
    (F(1, 2), F(4, 5), F(2, 25), F(3, 25)),
    (F(1, 2), F(1, 5), F(12, 25), F(13, 25)),
]
for world in (randomized, confounded):
    assert sum(row[0] for row in world) == 1
    assert all(0 < p < 1 and 0 < r0 < 1 and 0 < r1 < 1 for _, p, r0, r1 in world)

left = observed_table(randomized)
right = observed_table(confounded)
assert left == right == {(0, 0): F(3, 10), (0, 1): F(1, 5), (1, 0): F(2, 5), (1, 1): F(1, 10)}
observed_rd = observed_risk(left, 1) - observed_risk(left, 0)
causal_randomized = intervention_risk(randomized, 1) - intervention_risk(randomized, 0)
causal_confounded = intervention_risk(confounded, 1) - intervention_risk(confounded, 0)
assert (observed_rd, causal_randomized, causal_confounded) == (F(-1, 5), F(-1, 5), F(1, 25))

print('Identical observed joint probabilities in both synthetic worlds:')
for a, label in ((0, 'Untreated'), (1, 'Treated')):
    print(f'{label:>9}  survival={str(left[a, 0]):>4}  death={str(left[a, 1]):>4}')
for label, value in (
    ('Observed mortality risk difference, either world', observed_rd),
    ('Causal mortality risk difference, randomized world', causal_randomized),
    ('Causal mortality risk difference, confounded world', causal_confounded),
):
    print(f'{label}: {float(100 * value):+.0f} percentage points ({value})')
print('Exact agreement on every observed cell does not identify even the sign of the treatment effect.')
