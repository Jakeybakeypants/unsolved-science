from fractions import Fraction as F


def bernoulli(p, value):
    return p if value else 1 - p


def observed_law(strata):
    return {
        (baseline, policy, outcome): sum(
            weight * bernoulli(F(1, 4), baseline)
            * bernoulli(adoption, policy) * bernoulli(risks[policy], outcome)
            for weight, adoption, risks in strata
        )
        for baseline in (0, 1) for policy in (0, 1) for outcome in (0, 1)
    }


def observed_risk(law, policy):
    return sum(law[b, policy, 1] for b in (0, 1)) / sum(
        law[b, policy, y] for b in (0, 1) for y in (0, 1)
    )


def causal_effect(strata):
    return sum(weight * (risks[1] - risks[0]) for weight, adoption, risks in strata)


# Each stratum specifies its population weight, probability of policy adoption,
# and endpoint risks under no restriction and restriction, respectively.
random_adoption = [(F(1), F(1, 2), (F(3, 10), F(1, 5)))]
confounded_adoption = [
    (F(1, 2), F(4, 5), (F(1, 10), F(3, 20))),
    (F(1, 2), F(1, 5), (F(7, 20), F(2, 5))),
]
left = observed_law(random_adoption)
right = observed_law(confounded_adoption)
assert left == right and sum(left.values()) == 1
assert all(0 < adoption < 1 for _, adoption, _ in random_adoption + confounded_adoption)
assert causal_effect(random_adoption) == -F(1, 10)
assert causal_effect(confounded_adoption) == F(1, 20)
print('Total variation between full observable laws:', sum(abs(left[k] - right[k]) for k in left) / 2)
print('Observed follow-up risk without restriction: {:.1%}'.format(observed_risk(left, 0)))
print('Observed follow-up risk with restriction: {:.1%}'.format(observed_risk(left, 1)))
print('Observed contrast: {:+.1f} percentage points in both worlds'.format(100 * observed_risk(left, 1) - 100 * observed_risk(left, 0)))
for label, strata in [('Random adoption', random_adoption), ('Confounded adoption', confounded_adoption)]:
    print('{}: true intervention effect {:+.1f} percentage points'.format(label, 100 * causal_effect(strata)))
