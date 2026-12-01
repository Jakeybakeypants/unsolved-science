from fractions import Fraction as F


def summarize(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    effect = F(0)
    for weight, propensity, p0, p1 in strata:
        effect += weight * (p1 - p0)
        for a, pa, py in ((0, 1 - propensity, p0), (1, propensity, p1)):
            joint[a, 1] += weight * pa * py
            joint[a, 0] += weight * pa * (1 - py)
    return joint, effect


beneficial = [(F(1, 2), F(1, 2), F(3, 10), F(7, 10))] * 2
harmful = [
    (F(1, 2), F(9, 10), F(39, 40), F(31, 40)),
    (F(1, 2), F(1, 10), F(9, 40), F(1, 40)),
]
obs_b, ate_b = summarize(beneficial)
obs_h, ate_h = summarize(harmful)
tv = sum(abs(obs_b[k] - obs_h[k]) for k in obs_b) / 2
rates = {a: obs_b[a, 1] / (obs_b[a, 0] + obs_b[a, 1]) for a in (0, 1)}
gap = rates[1] - rates[0]
assert tv == 0 and gap == ate_b == F(2, 5) and ate_h == -F(1, 5)
print('Shared exact observed probabilities P(A, Y):', {k: str(v) for k, v in sorted(obs_b.items())})
print('Total variation between observed laws:', tv)
print(f'Observed outcome rates: comparison={rates[0]:.0%}, intervention={rates[1]:.0%}')
print(f'Observed intervention-minus-comparison gap: {100 * gap:+.0f} percentage points in both worlds')
print(f'True causal effects: {100 * ate_b:+.0f} and {100 * ate_h:+.0f} percentage points')
