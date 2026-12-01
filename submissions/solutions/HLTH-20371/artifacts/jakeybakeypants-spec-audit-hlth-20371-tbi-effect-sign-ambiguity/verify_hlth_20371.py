from fractions import Fraction as F

# A is early treatment for traumatic brain injury. Y is favorable recovery
# at six months. U is an unmeasured baseline prognostic stratum.
strata = (0, 1)
p_u = (F(1, 2), F(1, 2))
p_a1 = (F(1, 4), F(3, 4))


def implied_probabilities(risk):
    # risk[a][u] is the recovery probability under treatment a in stratum u.
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            total = F(0)
            for u in strata:
                pa = p_a1[u] if a else 1 - p_a1[u]
                py = risk[a][u] if y else 1 - risk[a][u]
                total += p_u[u] * pa * py
            joint[a, y] = total
    observed = tuple(joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1))
    interventional = tuple(sum(p_u[u] * risk[a][u] for u in strata) for a in (0, 1))
    assert sum(joint.values()) == 1
    return joint, observed, interventional


benefit = ((F(2, 5), F(2, 5)), (F(3, 5), F(3, 5)))
harm = ((F(1, 4), F(17, 20)), (F(3, 20), F(3, 4)))
joint_b, obs_b, do_b = implied_probabilities(benefit)
joint_h, obs_h, do_h = implied_probabilities(harm)
assert all(0 < p < 1 for p in p_a1)
assert joint_b == joint_h and obs_b == obs_h
observed_rd = obs_b[1] - obs_b[0]
effect_b = do_b[1] - do_b[0]
effect_h = do_h[1] - do_h[0]
assert observed_rd == effect_b == F(1, 5)
assert effect_h == -F(1, 10)
print('Identical observed joint law in both models:')
for (a, y), p in joint_b.items():
    print(f'  P(A={a}, Y={y}) = {p}')
print(f'Observed recovery difference in both models: {float(100 * observed_rd):+.1f} percentage points')
print(f'Causal recovery difference, benefit model: {float(100 * effect_b):+.1f} percentage points')
print(f'Causal recovery difference, harm model: {float(100 * effect_h):+.1f} percentage points')
print(f'Causal-effect discrepancy: {float(100 * (effect_b - effect_h)):.1f} percentage points')
print('Any independent cohort of any size observing only A and Y under this assignment process has the same data law in both models.')
