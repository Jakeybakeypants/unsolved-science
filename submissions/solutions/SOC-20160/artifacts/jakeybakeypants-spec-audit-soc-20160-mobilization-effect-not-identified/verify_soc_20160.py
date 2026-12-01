from fractions import Fraction
from itertools import product


def observational_joint(outcome):
    counts = dict.fromkeys(product((0, 1), repeat=2), 0)
    for latent_group, flip in product((0, 1), range(4)):
        mobilization = latent_group
        displacement = outcome(mobilization, latent_group, flip)
        counts[mobilization, displacement] += 1
    return {pair: Fraction(count, 8) for pair, count in counts.items()}


def intervention_rate(outcome, mobilization):
    return Fraction(sum(outcome(mobilization, latent_group, flip)
                        for latent_group, flip in product((0, 1), range(4))), 8)


def causal_outcome(mobilization, latent_group, flip):
    return mobilization ^ int(flip == 0)


def confounded_outcome(mobilization, latent_group, flip):
    return latent_group ^ int(flip == 0)


causal_joint = observational_joint(causal_outcome)
confounded_joint = observational_joint(confounded_outcome)
assert causal_joint == confounded_joint
assert all(probability > 0 for probability in causal_joint.values())
print('Shared observational P(mobilization, displacement):')
for pair, probability in causal_joint.items():
    print(f'  {pair}: {probability}')
observational_gap = (causal_joint[1, 1] / (causal_joint[1, 0] + causal_joint[1, 1])
                     - causal_joint[0, 1] / (causal_joint[0, 0] + causal_joint[0, 1]))
print(f'Observed risk difference in both models: {observational_gap}')
for name, outcome, expected in [('causal', causal_outcome, Fraction(1, 2)),
                                ('confounded', confounded_outcome, Fraction(0))]:
    untreated = intervention_rate(outcome, 0)
    treated = intervention_rate(outcome, 1)
    effect = treated - untreated
    assert effect == expected
    print(f'{name}: P(displacement | do(0))={untreated}, '
          f'P(displacement | do(1))={treated}, causal risk difference={effect}')
assert observational_gap == Fraction(1, 2)
