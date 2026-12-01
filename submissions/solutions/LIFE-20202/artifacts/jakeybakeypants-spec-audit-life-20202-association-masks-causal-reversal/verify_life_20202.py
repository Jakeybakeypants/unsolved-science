from fractions import Fraction as F
from math import log


def observed_and_effect(strata):
    joint = {(g, y): F(0) for g in (0, 1) for y in (0, 1)}
    effect = F(0)
    assert sum(row[0] for row in strata) == 1
    for weight, p_g1, risk_g0, risk_g1 in strata:
        assert weight > 0
        assert all(0 < p < 1 for p in (p_g1, risk_g0, risk_g1))
        for g, p_g, risk in ((0, 1 - p_g1, risk_g0), (1, p_g1, risk_g1)):
            joint[g, 0] += weight * p_g * (1 - risk)
            joint[g, 1] += weight * p_g * risk
        effect += weight * (risk_g1 - risk_g0)
    return joint, effect


model_a = [(F(1), F(1, 2), F(1, 4), F(3, 4))]
model_b = [
    (F(1, 2), F(1, 10), F(7, 40), F(3, 40)),
    (F(1, 2), F(9, 10), F(37, 40), F(33, 40)),
]
a, effect_a = observed_and_effect(model_a)
b, effect_b = observed_and_effect(model_b)
assert a == b == {(0, 0): F(3, 8), (0, 1): F(1, 8), (1, 0): F(1, 8), (1, 1): F(3, 8)}
assert effect_a == F(1, 2) and effect_b == -F(1, 10)
observed_rd = a[1, 1] / (a[1, 0] + a[1, 1]) - a[0, 1] / (a[0, 0] + a[0, 1])
assert observed_rd == F(1, 2)
counts = {(0, 0): 300, (0, 1): 100, (1, 0): 100, (1, 1): 300}
ll_a, ll_b = (sum(n * log(float(table[cell])) for cell, n in counts.items()) for table in (a, b))
assert ll_a == ll_b
print('Cell order: (G,Y) = (0,0), (0,1), (1,0), (1,1)')
print('Exact shared observed probabilities:', ', '.join(str(p) for p in a.values()))
print('Observed risk difference in both models:', observed_rd)
print('Example 800-record log-likelihood gap:', ll_a - ll_b)
print('Population interventional risk difference, model A:', effect_a)
print('Population interventional risk difference, model B:', effect_b)
print('Absolute causal discrepancy in percentage points:', 100 * abs(effect_a - effect_b))
print('Exact joint equality implies equal likelihood for every iid cohort observing only G and Y.')
