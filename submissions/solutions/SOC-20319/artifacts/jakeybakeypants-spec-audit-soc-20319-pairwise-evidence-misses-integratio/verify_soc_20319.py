from collections import Counter
from itertools import product
from math import log2


def population(flip_count):
    counts = Counter()
    for x, z in product(range(2), repeat=2):
        parity = x ^ z
        counts[x, z, parity] = 100 - flip_count
        counts[x, z, 1 - parity] = flip_count
    return counts


def marginal(counts, axes):
    result = Counter()
    for row, count in counts.items():
        result[tuple(row[axis] for axis in axes)] += count
    return result


def conditional_entropy(counts, predictors):
    joint = marginal(counts, predictors + (2,))
    totals = marginal(counts, predictors)
    size = sum(joint.values())
    return -sum(count / size * log2(count / totals[key[:-1]])
                for key, count in joint.items())


integrated = population(10)
null = population(50)
for axes in ((0, 1), (0, 2), (1, 2)):
    observed = marginal(integrated, axes)
    assert observed == marginal(null, axes)
    assert sorted(observed.values()) == [100] * 4
    print(f'Identical pairwise table for columns {axes}: {dict(sorted(observed.items()))}')

scores = []
for name, counts in [('joint signal', integrated), ('null', null)]:
    baseline = min(conditional_entropy(counts, (axis,)) for axis in (0, 1))
    joint = conditional_entropy(counts, (0, 1))
    gain = baseline - joint
    scores.append(gain)
    print(f'{name}: best single-measure log loss {baseline:.6f}, joint log loss {joint:.6f}, gain {gain:.6f} bits per case')

assert abs(scores[0] - 0.5310044064107188) < 1e-12
assert abs(scores[1]) < 1e-12
