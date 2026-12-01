from collections import Counter
from fractions import Fraction
from itertools import product


# Enumerate equally weighted habitat, assignment, and outcome states.
# Tube presence is more common in favorable habitat, with overlap in both habitats.
states = list(product(range(2), range(4), range(4)))


def outcome(model, habitat, noise, tube):
    if model == 'tube_effect':
        return int(noise < 1 + 2 * tube)
    return habitat


def observed_counts(model):
    counts = Counter()
    for habitat, assignment, noise in states:
        tube = int(assignment < 1 + 2 * habitat)
        counts[tube, outcome(model, habitat, noise, tube)] += 1
    return counts


def intervention_risk(model, tube):
    successes = sum(outcome(model, habitat, noise, tube)
                    for habitat, assignment, noise in states)
    return Fraction(successes, len(states))


models = ('tube_effect', 'habitat_only')
first, second = map(observed_counts, models)
assert first == second
assert set(first.values()) == {4, 12} and len(first) == 4
observed_gap = Fraction(first[1, 1], first[1, 0] + first[1, 1]) - Fraction(first[0, 1], first[0, 0] + first[0, 1])
assert observed_gap == Fraction(1, 2)
print('Shared exact observational probabilities:')
for (tube, survival), count in sorted(first.items()):
    print(f'  P(tube={tube}, survival={survival}) = {Fraction(count, len(states))}')
print(f'Shared observed survival gap = {observed_gap}')
effects = []
for model in models:
    without_tube = intervention_risk(model, 0)
    with_tube = intervention_risk(model, 1)
    effects.append(with_tube - without_tube)
    print(f'{model}: risk without tube = {without_tube}, with tube = {with_tube}, causal difference = {effects[-1]}')
assert effects == [Fraction(1, 2), Fraction(0)]
print('Exact observational fit leaves a 50-percentage-point ambiguity in the causal effect.')
