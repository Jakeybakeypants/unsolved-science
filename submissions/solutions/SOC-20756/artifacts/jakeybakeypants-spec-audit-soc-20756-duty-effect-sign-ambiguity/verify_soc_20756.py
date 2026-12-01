from fractions import Fraction as F
from itertools import product


def observable_joint(assignment, risk_without, risk_with):
    joint = {}
    for t, y in product(range(2), repeat=2):
        joint[t, y] = F(0)
        for u in range(2):
            treatment_prob = assignment[u] if t else 1 - assignment[u]
            risk = (risk_with if t else risk_without)[u]
            joint[t, y] += F(1, 2) * treatment_prob * (risk if y else 1 - risk)
    effect = sum(risk_with[u] - risk_without[u] for u in range(2)) / 2
    return joint, effect


randomized, effect_a = observable_joint(
    (F(1, 2), F(1, 2)), (F(2, 5), F(2, 5)), (F(3, 5), F(3, 5))
)
confounded, effect_b = observable_joint(
    (F(1, 10), F(9, 10)), (F(7, 20), F(17, 20)), (F(3, 20), F(13, 20))
)
assert randomized == confounded == {
    (0, 0): F(3, 10), (0, 1): F(1, 5),
    (1, 0): F(1, 5), (1, 1): F(3, 10)
}
assert effect_a == F(1, 5) and effect_b == -F(1, 5)
print(f'Maximum absolute difference between observable cell probabilities: {max(abs(randomized[k] - confounded[k]) for k in randomized)}')
for label, joint, effect in [('A: randomized adoption', randomized, effect_a), ('B: confounded adoption', confounded, effect_b)]:
    contrast = joint[1, 1] / (joint[1, 0] + joint[1, 1]) - joint[0, 1] / (joint[0, 0] + joint[0, 1])
    assert contrast == F(1, 5)
    print(f'{label}: observed difference = {float(contrast):+.0%}; causal effect = {float(effect):+.0%} (percentage points)')

# Consistency fixes the observed potential outcome. The unobserved one can
# independently be zero or one in each observed cell to attain the bounds.
extrema = []
for missing_y1, missing_y0 in product(range(2), repeat=2):
    ey1 = randomized[1, 1] + missing_y1 * (randomized[0, 0] + randomized[0, 1])
    ey0 = randomized[0, 1] + missing_y0 * (randomized[1, 0] + randomized[1, 1])
    extrema.append(ey1 - ey0)
assert (min(extrema), max(extrema)) == (F(-2, 5), F(3, 5))
print(f'Sharp causal bounds under consistency alone: [{float(min(extrema)):.0%}, {float(max(extrema)):+.0%}] (percentage points)')
