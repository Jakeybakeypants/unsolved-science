from fractions import Fraction as F

# Two equally common baseline severity strata, not recorded in the analysis.
weights = (F(1, 2), F(1, 2))
propensity = (F(4, 5), F(1, 5))


def evaluate(risk_without, risk_with):
    table = {}
    for a, risks in enumerate((risk_without, risk_with)):
        for y in (0, 1):
            table[a, y] = sum(
                w * (p if a else 1 - p) * (r if y else 1 - r)
                for w, p, r in zip(weights, propensity, risks)
            )
    effect = sum(w * (r1 - r0) for w, r0, r1 in zip(weights, risk_without, risk_with))
    return table, effect


benefit, benefit_effect = evaluate((F(2, 5), F(2, 5)), (F(1, 5), F(1, 5)))
harm, harm_effect = evaluate((F(2, 25), F(12, 25)), (F(3, 25), F(13, 25)))
assert benefit == harm
assert benefit_effect == -F(1, 5) and harm_effect == F(1, 25)
print('Expected counts per 1000 in either world:')
for a in (0, 1):
    print(f'  Treatment={a}: no failure={1000 * benefit[a, 0]}, failure={1000 * benefit[a, 1]}')
risks = [benefit[a, 1] / (benefit[a, 0] + benefit[a, 1]) for a in (0, 1)]
observed = risks[1] - risks[0]
brier = sum(benefit[a, y] * (risks[a] - y) ** 2 for a in (0, 1) for y in (0, 1))
assert observed == -F(1, 5) and brier == F(1, 5)
print(f'Observed failure difference in both worlds: {100 * float(observed):+.0f} percentage points')
print(f'Population Brier score of the same calibrated predictor in both worlds: {float(brier):.2f}')
print(f'True causal risk difference in world A: {100 * float(benefit_effect):+.0f} percentage points')
print(f'True causal risk difference in world B: {100 * float(harm_effect):+.0f} percentage points')
