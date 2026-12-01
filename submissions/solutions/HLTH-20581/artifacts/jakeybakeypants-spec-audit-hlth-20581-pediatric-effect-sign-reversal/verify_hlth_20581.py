from fractions import Fraction as F
from math import exp, log, sqrt


def audit(high_risk_share, endpoint_risks):
    # Indices: a is vaccination status, u is baseline risk stratum.
    p_a = (F(1, 2), F(1, 2))
    p_u1 = sum(p_a[a] * high_risk_share[a] for a in range(2))
    joint = {}
    intervention = []
    for a in range(2):
        q = high_risk_share[a]
        low, high = endpoint_risks[a]
        observed = (1 - q) * low + q * high
        joint[a, 1] = p_a[a] * observed
        joint[a, 0] = p_a[a] * (1 - observed)
        intervention.append((1 - p_u1) * low + p_u1 * high)
    propensity_low = p_a[1] * (1 - high_risk_share[1]) / (1 - p_u1)
    propensity_high = p_a[1] * high_risk_share[1] / p_u1
    assert 0 < propensity_low < 1 and 0 < propensity_high < 1
    return joint, tuple(intervention), (propensity_low, propensity_high)


protective = audit((F(2, 5), F(2, 5)), ((F(1, 50), F(1, 50)), (F(1, 100), F(1, 100))))
harmful = audit((F(7, 10), F(1, 10)), ((F(1, 400), F(11, 400)), (F(3, 400), F(13, 400))))
assert protective[0] == harmful[0]
joint = protective[0]
assert joint == {(0, 0): F(49, 100), (0, 1): F(1, 100), (1, 0): F(99, 200), (1, 1): F(1, 200)}
assert protective[1] == (F(1, 50), F(1, 100))
assert harmful[1] == (F(1, 80), F(7, 400))
print('Identical observed joint distribution:', {k: str(v) for k, v in sorted(joint.items())})
print('Representative counts in a cohort of 40000:', {k: int(v * 40000) for k, v in sorted(joint.items())})
n = 20000
control_events = int(joint[0, 1] * 40000)
vaccinated_events = int(joint[1, 1] * 40000)
rr = vaccinated_events / control_events
se = sqrt(1 / vaccinated_events + 1 / control_events - 2 / n)
print(f'Crude RR = {rr:.3f}; illustrative 95% log-Wald CI = [{exp(log(rr) - 1.96 * se):.3f}, {exp(log(rr) + 1.96 * se):.3f}]')
for label, (_, (r0, r1), propensity) in [('Protective world', protective), ('Harmful world', harmful)]:
    print(f'{label}: intervention risks {float(r0):.4%} vs {float(r1):.4%}; causal RR = {float(r1 / r0):.2f}; vaccinated-minus-unvaccinated risk difference = {float(r1 - r0) * 100:+.2f} percentage points; stratum vaccination propensities = {tuple(map(str, propensity))}')
print('Exact observable equality with opposite causal signs; specification counterexample, not a test of a live adapter.')
