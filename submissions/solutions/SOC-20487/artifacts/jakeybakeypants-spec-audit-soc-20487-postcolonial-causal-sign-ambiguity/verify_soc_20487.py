from fractions import Fraction as F


def observed_and_effect(p_a, p_y):
    # U is an unobserved binary background factor with equal probabilities.
    # A is institutional continuity; Y is a defined enforcement outcome.
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                F(1, 2) * (p_a[u] if a else 1 - p_a[u])
                * (p_y[u][a] if y else 1 - p_y[u][a])
                for u in (0, 1)
            )
    effect = sum(F(1, 2) * (row[1] - row[0]) for row in p_y)
    return joint, effect


assignment = (F(1, 10), F(9, 10))
positive = ((F(26, 100), F(64, 100)),) * 2
negative = ((F(2, 10), F(1, 10)), (F(8, 10), F(7, 10)))
joint_pos, effect_pos = observed_and_effect(assignment, positive)
joint_neg, effect_neg = observed_and_effect(assignment, negative)
assert joint_pos == joint_neg
assert all(p > 0 for p in joint_pos.values())
assert effect_pos == F(38, 100) and effect_neg == -F(10, 100)
assert F(0) < min(assignment) <= max(assignment) < F(1)
rate0 = joint_pos[0, 1] / (joint_pos[0, 0] + joint_pos[0, 1])
rate1 = joint_pos[1, 1] / (joint_pos[1, 0] + joint_pos[1, 1])
assert rate1 - rate0 == effect_pos
print('Synthetic identification counterexample, not evidence about Pakistan')
print('Shared exact counts per 1000, ordered by (A,Y):')
for cell, prob in sorted(joint_pos.items()):
    print(f'  {cell}: {prob * 1000}')
print(f'Maximum observed cell-probability gap: {max(abs(joint_pos[k] - joint_neg[k]) for k in joint_pos)}')
print(f'Observed rates: A=0 {float(rate0):.2%}; A=1 {float(rate1):.2%}')
print(f'Observed risk difference: {100 * float(rate1 - rate0):+.0f} percentage points')
print(f'Interventional risk differences: {100 * float(effect_pos):+.0f} and {100 * float(effect_neg):+.0f} percentage points')
print('Every sample of observed pairs has the same likelihood under both models.')
