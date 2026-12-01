from itertools import product


def identity(x):
    return x


def double_negation(x):
    return 1 - (1 - x)


inputs = (0, 1)
implementations = (('return x', identity), ('return 1 - (1 - x)', double_negation))
agreement = sum(identity(x) == double_negation(x) for x in inputs)
pairs = tuple(product(implementations, repeat=2))
behavior_labels = [all(f(x) == g(x) for x in inputs) for (_, f), (_, g) in pairs]
source_labels = [a == b for (a, _), (b, _) in pairs]
disagreements = sum(a != b for a, b in zip(behavior_labels, source_labels))
assert agreement == len(inputs)
assert disagreements == 2
print(f'Exhaustive input-output agreement: {agreement}/{len(inputs)}')
print(f'Distinct source bodies: {len({body for body, _ in implementations})}')
print(f'Sameness verdicts differ on {disagreements}/{len(pairs)} ordered pairs')
print('For the distinct implementations, behavioral equivalence is true and exact source identity is false.')
