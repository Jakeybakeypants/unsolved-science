from fractions import Fraction as Q

# A=0 is pan-T-cell depletion; A=1 is selective graft engineering.
# Y=1 is an illustrative one-year clinical failure endpoint.
# Each row gives Pr(U), Pr(A=1|U), Pr(Y(0)=1|U), Pr(Y(1)=1|U).
# In each world, assignment is independent of potential outcomes given U.
benefit = [(Q(1), Q(1, 2), Q(35, 100), Q(25, 100))]
harm = [
    (Q(1, 2), Q(3, 4), Q(5, 100), Q(15, 100)),
    (Q(1, 2), Q(1, 4), Q(45, 100), Q(55, 100)),
]

def exact_laws(rows):
    joint = {(a, y): Q(0) for a in (0, 1) for y in (0, 1)}
    policy_risk = [Q(0), Q(0)]
    for weight, propensity, risk_pan, risk_selective in rows:
        assert 0 < propensity < 1
        for a, pa, risk in [(0, 1 - propensity, risk_pan), (1, propensity, risk_selective)]:
            joint[a, 0] += weight * pa * (1 - risk)
            joint[a, 1] += weight * pa * risk
            policy_risk[a] += weight * risk
    assert sum(joint.values()) == 1
    return joint, policy_risk

observed, risks_benefit = exact_laws(benefit)
observed_harm, risks_harm = exact_laws(harm)
assert observed == observed_harm
pred = {a: observed[a, 1] / (observed[a, 0] + observed[a, 1]) for a in (0, 1)}
public_constant = sum(observed[a, 1] for a in (0, 1))

def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())

baseline_score = brier(observed, {0: public_constant, 1: public_constant})
score = brier(observed, pred)
assert score == brier(observed_harm, pred) == Q(83, 400)
assert baseline_score - score == Q(1, 400)
effect_benefit = risks_benefit[1] - risks_benefit[0]
effect_harm = risks_harm[1] - risks_harm[0]
assert effect_benefit == -effect_harm == -Q(1, 10)
print('Exact observed joint laws identical:', observed == observed_harm)
print(f'Observed failure: pan={float(pred[0]):.0%}, selective={float(pred[1]):.0%}')
print(f'Brier in both worlds: baseline={float(baseline_score):.4f}, candidate={float(score):.4f}, improvement={float(baseline_score - score):.4f}')
for name, risks, effect in [('Benefit', risks_benefit, effect_benefit), ('Harm', risks_harm, effect_harm)]:
    print(f'{name} world: all-pan risk={float(risks[0]):.0%}, all-selective risk={float(risks[1]):.0%}, selective minus pan={float(100 * effect):+.0f} percentage points')
