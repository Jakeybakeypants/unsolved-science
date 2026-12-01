from fractions import Fraction as F
from math import log

# A is positive peer feedback and Y is success on a motor task.
# Model 1 assigns feedback at random and gives it a causal effect.
p_success = {0: F(1, 5), 1: F(4, 5)}
cells = [(a, y) for a in (0, 1) for y in (0, 1)]
causal_joint = {
    (a, y): F(1, 2) * (p_success[a] if y else 1 - p_success[a])
    for a, y in cells
}

# Model 2 has a latent binary baseline skill U. Feedback and success
# are independent given skill, and feedback has no causal effect.
p_feedback_given_skill = {0: F(1, 10), 1: F(9, 10)}
p_success_given_skill = {0: F(1, 8), 1: F(7, 8)}
confounded_joint = {}
for a, y in cells:
    confounded_joint[a, y] = F(0)
    for u in (0, 1):
        pa = p_feedback_given_skill[u]
        py = p_success_given_skill[u]
        confounded_joint[a, y] += F(1, 2) * (pa if a else 1 - pa) * (py if y else 1 - py)

assert causal_joint == confounded_joint
risk_given_feedback = {
    a: confounded_joint[a, 1] / sum(confounded_joint[a, y] for y in (0, 1))
    for a in (0, 1)
}
observed_gap = risk_given_feedback[1] - risk_given_feedback[0]
causal_gap = p_success[1] - p_success[0]
# Under assigned feedback, both arms in model 2 retain the same skill mix.
null_arm_risk = sum(p_success_given_skill.values()) / 2
null_gap = null_arm_risk - null_arm_risk
assert observed_gap == causal_gap == F(3, 5) and null_gap == 0

counts = {cell: int(1000 * mass) for cell, mass in causal_joint.items()}
print('Observational replication counts by (feedback, success):', counts)
for name, joint in [('causal', causal_joint), ('confounded', confounded_joint)]:
    accuracy = joint[0, 0] + joint[1, 1]
    mean_loss = -sum(counts[cell] * log(float(joint[cell])) for cell in cells) / sum(counts.values())
    print(f'{name}: prediction accuracy={float(accuracy):.3f}, mean joint log loss={mean_loss:.6f}')
print(f'Observed success gap in both models: {100 * float(observed_gap):.1f} percentage points')
print(f'Success gap under randomly assigned feedback: causal={100 * float(causal_gap):.1f}, confounded={100 * float(null_gap):.1f} percentage points')
