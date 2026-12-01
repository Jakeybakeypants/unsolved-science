from fractions import Fraction as Q
from math import prod

# Four input types: an observed pair and a rare pair.
mass = (Q(99, 200), Q(99, 200), Q(1, 200), Q(1, 200))
rare = (2, 3)
models = ((0, 1, 0, 1), (0, 1, 1, 0))
# Each possible target world uses one of the two labeling rules.
worlds = models
test = [(0, 0), (1, 1)] * 50


def likelihood(labels):
    return prod(mass[x] if labels[x] == y else Q(0) for x, y in test)


def accuracy(model, labels, inputs):
    return sum(mass[x] for x in inputs if model[x] == labels[x]) / sum(mass[x] for x in inputs)


empirical = [Q(sum(model[x] == y for x, y in test), len(test)) for model in models]
priors = [sum(mass[x] for x, y in enumerate(labels) if y == 1) for labels in worlds]
pop = [[accuracy(model, labels, range(4)) for model in models] for labels in worlds]
group = [[accuracy(model, labels, rare) for model in models] for labels in worlds]
p_no_rare = (mass[0] + mass[1]) ** len(test)
assert empirical == [1, 1]
assert priors == [Q(1, 2), Q(1, 2)]
assert likelihood(worlds[0]) == likelihood(worlds[1]) > 0
assert pop == [[1, Q(99, 100)], [Q(99, 100), 1]]
assert group == [[1, 0], [0, 1]]
assert Q(36, 100) < p_no_rare < Q(37, 100)
print('Exact test accuracies, A and B:', *empirical)
print('Target positive-label prior in each world:', *priors)
print('Exact likelihood of this test record is positive and identical in both worlds.')
for w in range(2):
    print(f'World {w + 1}: exact target accuracy A/B = {pop[w][0]}, {pop[w][1]}; rare-group accuracy A/B = {group[w][0]}, {group[w][1]}')
print(f'Probability an IID test of 100 misses the rare group: (99/100)^100 = {float(p_no_rare):.6f}')
