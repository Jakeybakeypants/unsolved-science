from fractions import Fraction
from itertools import product


def measure(model, intervention=None):
    joint = {(a, y): Fraction(0) for a, y in product((0, 1), repeat=2)}
    for fair, noise in product((0, 1), repeat=2):
        weight = Fraction(1, 2) * (Fraction(1, 4) if noise else Fraction(3, 4))
        if model == 'causal':
            adoption = fair if intervention is None else intervention
            integration = adoption ^ noise
        else:
            adoption = (fair ^ noise) if intervention is None else intervention
            integration = fair
        joint[adoption, integration] += weight
    assert sum(joint.values()) == 1
    return joint


def intervention_effect(model):
    return measure(model, 1)[1, 1] - measure(model, 0)[0, 1]


causal = measure('causal')
confounded = measure('confounded')
max_error = max(abs(causal[cell] - confounded[cell]) for cell in causal)
observed_gap = causal[1, 1] / (causal[1, 0] + causal[1, 1]) - causal[0, 1] / (causal[0, 0] + causal[0, 1])
causal_effect = intervention_effect('causal')
confounded_effect = intervention_effect('confounded')
assert max_error == 0 and all(value > 0 for value in causal.values())
assert observed_gap == causal_effect == Fraction(1, 2)
assert confounded_effect == 0
print('Joint probabilities for (adoption, integration) = 00, 01, 10, 11:', ', '.join(map(str, causal.values())))
print('Maximum absolute difference between observational tables:', max_error)
print('Observed integration probability gap in both models:', observed_gap)
print('Interventional integration probability gap, causal model:', causal_effect)
print('Interventional integration probability gap, confounded model:', confounded_effect)
