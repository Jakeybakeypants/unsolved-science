from fractions import Fraction as F


def audit(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    risks = [F(0), F(0)]
    for weight, p_treated, p_y0, p_y1 in strata:
        for a, p_y in enumerate((p_y0, p_y1)):
            p_a = p_treated if a else 1 - p_treated
            joint[a, 1] += weight * p_a * p_y
            joint[a, 0] += weight * p_a * (1 - p_y)
            risks[a] += weight * p_y
    return joint, risks[1] - risks[0]


# A = support received; Y = stable housing at six months.
# Rows contain stratum weight, treatment probability, and the two potential outcome risks.
benefit = [(F(1), F(1, 2), F(27, 100), F(73, 100))]
harm = [
    (F(1, 2), F(1, 10), F(2, 10), F(1, 10)),
    (F(1, 2), F(9, 10), F(9, 10), F(8, 10)),
]
observed_benefit, effect_benefit = audit(benefit)
observed_harm, effect_harm = audit(harm)
assert observed_benefit == observed_harm
assert effect_benefit == F(46, 100)
assert effect_harm == -F(10, 100)
joint = observed_benefit
association = joint[1, 1] / (joint[1, 0] + joint[1, 1]) - joint[0, 1] / (joint[0, 0] + joint[0, 1])
assert association == F(46, 100)
print('Both models have the same exact observed joint distribution:')
for (a, y), p in sorted(joint.items()):
    print(f'  P(A={a}, Y={y}) = {p}')
print(f'Observed treated-minus-untreated difference: {100 * float(association):+.0f} percentage points in both models')
print(f'True causal effect: {100 * float(effect_benefit):+.0f} points in the benefit model, {100 * float(effect_harm):+.0f} points in the harm model')
print('No sample of treatment and outcome alone can distinguish these two models, regardless of sample size.')
