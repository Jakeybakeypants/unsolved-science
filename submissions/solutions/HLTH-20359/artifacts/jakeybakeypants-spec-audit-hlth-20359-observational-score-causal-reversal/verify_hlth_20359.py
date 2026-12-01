from fractions import Fraction as F

# Synthetic example: A=1 adds preoperative nutrition to a fixed early
# postoperative regimen; Y=1 denotes a complication by a fixed horizon.
# U is an unmeasured preoperative risk stratum with equal prevalence.
# Within each U, assignment is independent of the potential outcomes.
propensity = (F(1, 5), F(4, 5))
worlds = {
    'benefit': ((F(3, 10), F(1, 5)), (F(3, 10), F(1, 5))),
    'harm': ((F(7, 20), F(14, 25)), (F(1, 10), F(11, 100))),
}


def observed_joint(risks):
    out = {}
    for a in (0, 1):
        for y in (0, 1):
            out[a, y] = sum(
                F(1, 2) * (p if a else 1 - p)
                * (risks[u][a] if y else 1 - risks[u][a])
                for u, p in enumerate(propensity)
            )
    return out


def brier(joint, prediction):
    return sum(mass * (prediction[a] - y) ** 2
               for (a, y), mass in joint.items())


joints = {name: observed_joint(risks) for name, risks in worlds.items()}
assert joints['benefit'] == joints['harm']
shared = joints['benefit']
print('Identical observed P(A,Y) in both worlds:')
for (a, y), mass in sorted(shared.items()):
    print(f'  P(A={a},Y={y}) = {mass}')
pooled = sum(mass for (a, y), mass in shared.items() if y)
conditional = tuple(shared[a, 1] / (shared[a, 0] + shared[a, 1])
                    for a in (0, 1))
baseline = brier(shared, (pooled, pooled))
score = brier(shared, conditional)
assert baseline - score == F(1, 400)
print(f'Both worlds: Brier {float(score):.4f} vs illustrative pooled baseline {float(baseline):.4f}')
deltas = {}
for name, risks in worlds.items():
    risk0, risk1 = (sum(row[a] for row in risks) / 2 for a in (0, 1))
    deltas[name] = risk1 - risk0
    print(f'{name}: P(Y=1 | do(A=0))={float(risk0):.3f}, P(Y=1 | do(A=1))={float(risk1):.3f}, difference={float(deltas[name]):+.3f}')
assert deltas == {'benefit': F(-1, 10), 'harm': F(11, 100)}
print('PROOF: Same observable distribution and baseline improvement, opposite signs of the intervention effect.')
