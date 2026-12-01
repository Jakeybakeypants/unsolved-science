from collections import defaultdict
from fractions import Fraction
from itertools import product


def joint(model, intervention=None):
    distribution = defaultdict(Fraction)
    flip_probabilities = tuple(Fraction(n, 10) for n in (2, 1, 2, 3))
    for root, *flips in product((0, 1), repeat=5):
        weight = Fraction(1, 2)
        for flip, probability in zip(flips, flip_probabilities):
            weight *= probability if flip else 1 - probability
        if model == 'causal':
            exposure = root if intervention is None else intervention
            outcome_driver = exposure ^ flips[0]
        else:
            exposure = root ^ flips[0] if intervention is None else intervention
            outcome_driver = root
        outcomes = tuple(outcome_driver ^ flip for flip in flips[1:])
        distribution[(exposure, *outcomes)] += weight
    assert sum(distribution.values()) == 1
    return distribution


def risks(distribution):
    return tuple(sum(weight for cells, weight in distribution.items() if cells[index])
                 for index in (1, 2, 3))


def effects(model):
    return tuple(high - low for high, low in zip(risks(joint(model, 1)), risks(joint(model, 0))))


causal = joint('causal')
confounded = joint('confounded')
assert len(causal) == len(confounded) == 16
assert min(causal.values()) > 0 and causal == confounded
causal_effects = effects('causal')
confounded_effects = effects('confounded')
assert causal_effects == (Fraction(12, 25), Fraction(9, 25), Fraction(6, 25))
assert confounded_effects == (0, 0, 0)
print('Positive observational cells:', len(causal))
print('Maximum absolute observational cell probability difference:', max(abs(causal[cell] - confounded[cell]) for cell in causal))
print('Outcome order: physical, cognitive, behavioral impairment')
print('Causal model interventional risk differences:', ', '.join(map(str, causal_effects)))
print('Confounded model interventional risk differences:', ', '.join(map(str, confounded_effects)))