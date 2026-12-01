from fractions import Fraction as F


def joint_distribution(states):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, exposure, outcome_by_exposure in states:
        for a, exposure_probability in enumerate((1 - exposure, exposure)):
            outcome = outcome_by_exposure[a]
            joint[a, 0] += weight * exposure_probability * (1 - outcome)
            joint[a, 1] += weight * exposure_probability * outcome
    return joint


def causal_risk_difference(states):
    return sum(weight * (outcomes[1] - outcomes[0]) for weight, _, outcomes in states)


low, high = F(1, 5), F(4, 5)
# A denotes alum activity and Y denotes settlement growth.
causal = [(F(1), F(1, 2), (low, high))]
# Two equally prevalent site types differ in growth prospects and alum activity.
confounded = [(F(1, 2), low, (F(0), F(0))),
              (F(1, 2), high, (F(1), F(1)))]
causal_joint = joint_distribution(causal)
confounded_joint = joint_distribution(confounded)
total_variation = sum(abs(causal_joint[cell] - confounded_joint[cell])
                      for cell in causal_joint) / 2
risk_given_active = causal_joint[1, 1] / (causal_joint[1, 0] + causal_joint[1, 1])
risk_given_inactive = causal_joint[0, 1] / (causal_joint[0, 0] + causal_joint[0, 1])
observed_difference = risk_given_active - risk_given_inactive
causal_effect = causal_risk_difference(causal)
confounded_effect = causal_risk_difference(confounded)
assert sum(causal_joint.values()) == sum(confounded_joint.values()) == 1
assert all(probability > 0 for probability in causal_joint.values())
assert total_variation == 0
assert observed_difference == causal_effect == F(3, 5)
assert confounded_effect == 0
for cell, probability in causal_joint.items():
    print(f'P(A={cell[0]}, Y={cell[1]}) = {probability} in both models')
print(f'Observable total variation distance = {total_variation}')
print(f'Observed growth risk difference = {observed_difference}')
print(f'Interventional growth risk difference = {causal_effect} versus {confounded_effect}')