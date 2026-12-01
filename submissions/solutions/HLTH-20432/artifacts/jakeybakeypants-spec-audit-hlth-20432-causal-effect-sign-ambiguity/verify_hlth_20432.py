from fractions import Fraction as F


def observed_law(risks):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for propensity, (risk_no, risk_yes) in zip((F(1, 5), F(4, 5)), risks):
        for a, arm_probability, risk in ((0, 1 - propensity, risk_no), (1, propensity, risk_yes)):
            joint[a, 0] += arm_probability * (1 - risk) / 2
            joint[a, 1] += arm_probability * risk / 2
    return joint


def intervention_risks(risks):
    return tuple(sum(row[a] for row in risks) / 2 for a in (0, 1))


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


# Two equally prevalent unobserved strata, ordered from lower to higher risk.
# Risk entries are 10-year mortality under no surgery and under surgery.
world_a = ((F(80, 1000), F(40, 1000)), (F(180, 1000), F(140, 1000)))
world_b = ((F(96, 1000), F(104, 1000)), (F(116, 1000), F(124, 1000)))
law_a = observed_law(world_a)
law_b = observed_law(world_b)
assert law_a == law_b
print('Identical exact joint distribution P(surgery, death):', law_a)

baseline = (F(11, 100), F(11, 100))
predictor = (F(10, 100), F(12, 100))
base_score = brier(law_a, baseline)
score = brier(law_a, predictor)
assert score == brier(law_b, predictor)
assert base_score - score == F(1, 10000)
print(f'In both worlds, observational Brier loss: {float(base_score):.4f} baseline vs {float(score):.4f} predictor')

no_a, yes_a = intervention_risks(world_a)
no_b, yes_b = intervention_risks(world_b)
effect_a, effect_b = yes_a - no_a, yes_b - no_b
assert effect_a == F(-4, 100) and effect_b == F(8, 1000)
print(f'World A intervention risks, no surgery vs surgery: {float(no_a):.1%} vs {float(yes_a):.1%}')
print(f'World B intervention risks, no surgery vs surgery: {float(no_b):.1%} vs {float(yes_b):.1%}')
print(f'Causal risk differences: {float(100 * effect_a):+.1f} vs {float(100 * effect_b):+.1f} percentage points')
print(f'Any single effect estimate based only on the shared law misses by at least {float(50 * (effect_b - effect_a)):.1f} percentage points in one world')
