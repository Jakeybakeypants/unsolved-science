from fractions import Fraction as F


def make_world(rates):
    # Each row is assigned strategy, survival if stopped, survival if continued.
    return [(a, int(i < stop), int(i < cont))
            for a, (stop, cont) in enumerate(rates)
            for i in range(100)]


def observed(world):
    return [(a, (stop, cont)[a]) for a, stop, cont in world]


def policy_values(world):
    return tuple(F(sum(row[j] for row in world), len(world)) for j in (1, 2))


def brier(rows, predictions):
    return sum((predictions[a] - y) ** 2 for a, y in rows) / len(rows)


world_a = make_world(((80, 60), (80, 60)))
world_b = make_world(((80, 90), (30, 60)))
rows = observed(world_a)
assert rows == observed(world_b)
pooled = F(sum(y for _, y in rows), len(rows))
conditional = tuple(F(sum(y for a, y in rows if a == j),
                      sum(a == j for a, _ in rows)) for j in (0, 1))
baseline = brier(rows, (pooled, pooled))
score = brier(rows, conditional)
assert (baseline, score) == (F(21, 100), F(20, 100))
pick = max(range(2), key=conditional.__getitem__)
labels = ('stop', 'continue')
print('Observed survival: stop=80/100, continue=60/100 in both worlds')
print(f'Observational Brier score: pooled baseline={float(baseline):.3f}, action-conditional model={float(score):.3f}')
for name, world in zip(('A', 'B'), (world_a, world_b)):
    values = policy_values(world)
    best = max(range(2), key=values.__getitem__)
    regret = max(values) - values[pick]
    print(f'World {name}: survival if all stop={float(values[0]):.2f}, if all continue={float(values[1]):.2f}; optimal={labels[best]}; regret of observational choice={float(regret):.2f}')
assert policy_values(world_a) == (F(4, 5), F(3, 5))
assert policy_values(world_b) == (F(11, 20), F(3, 4))
assert max(policy_values(world_b)) - policy_values(world_b)[pick] == F(1, 5)
