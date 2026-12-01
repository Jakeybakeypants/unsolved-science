from fractions import Fraction as F

# A is radioiodine treatment, U is unmeasured baseline risk,
# and Y is a breast cancer diagnosis within a fixed follow-up window.
P_TREAT = (F(1, 5), F(4, 5))
WORLDS = {
    'Harmful': ((F(18, 1000), F(18, 1000)), (F(42, 1000), F(42, 1000))),
    'Protective': ((F(8, 1000), F(58, 1000)), (F(2, 1000), F(52, 1000))),
}


def observed_joint(risks):
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                F(1, 2)
                * (P_TREAT[u] if a else 1 - P_TREAT[u])
                * (risks[a][u] if y else 1 - risks[a][u])
                for u in (0, 1)
            )
    return joint


def causal_effect(risks):
    return sum(risks[1][u] - risks[0][u] for u in (0, 1)) / 2


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


harmful, protective = WORLDS.values()
joint = observed_joint(harmful)
assert joint == observed_joint(protective)
assert sum(joint.values()) == 1
conditional = {a: joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)}
pooled = sum(joint[a, 1] for a in (0, 1))
baseline = brier(joint, {0: pooled, 1: pooled})
score = brier(joint, conditional)
assert baseline - score == F(144, 1000000)
assert causal_effect(harmful) == F(24, 1000)
assert causal_effect(protective) == -F(6, 1000)
print(f'Identical observed risks in both worlds: untreated={conditional[0]:.2%}, treated={conditional[1]:.2%}')
print(f'Brier scores in both worlds: pooled baseline={baseline:.6f}, treatment-stratified={score:.6f}, gain={baseline - score:.6f}')
for name, risks in WORLDS.items():
    print(f'{name} world true causal risk difference: {100 * causal_effect(risks):+.2f} percentage points')
