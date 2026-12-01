from fractions import Fraction
from itertools import product


def measure(model):
    joint = {(a, y): Fraction(0) for a, y in product(range(2), repeat=2)}
    interventional_means = [Fraction(0), Fraction(0)]
    for u, noise in product(range(2), repeat=2):
        weight = Fraction(1 if noise else 3, 8)
        a, y = model(u, noise)
        joint[a, y] += weight
        for assigned_a in range(2):
            _, assigned_y = model(u, noise, assigned_a)
            interventional_means[assigned_a] += weight * assigned_y
    observed_gap = joint[1, 1] / (joint[1, 0] + joint[1, 1]) - joint[0, 1] / (joint[0, 0] + joint[0, 1])
    causal_effect = interventional_means[1] - interventional_means[0]
    return joint, observed_gap, causal_effect


def causal(u, noise, assigned_a=None):
    a = u if assigned_a is None else assigned_a
    return a, a ^ noise


def confounded(u, noise, assigned_a=None):
    a = u ^ noise if assigned_a is None else assigned_a
    return a, u


causal_joint, causal_gap, causal_effect = measure(causal)
confounded_joint, confounded_gap, confounded_effect = measure(confounded)
assert causal_joint == confounded_joint
assert all(probability > 0 for probability in causal_joint.values())
assert causal_gap == confounded_gap == Fraction(1, 2)
assert (causal_effect, confounded_effect) == (Fraction(1, 2), Fraction(0))
print('Shared joint probabilities for (curriculum change, favorable outcome):')
for cell, probability in sorted(causal_joint.items()):
    print(f'  {cell}: {probability}')
print(f'Observed outcome gap in both models: {causal_gap}')
print(f'Causal effect under curriculum assignment in the causal model: {causal_effect}')
print(f'Causal effect under curriculum assignment in the confounded model: {confounded_effect}')
