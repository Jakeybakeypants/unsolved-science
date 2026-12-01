from fractions import Fraction


def contains_with_cost(items, query):
    comparisons = 0
    for item in items:
        comparisons += 1
        if item == query:
            return True, comparisons
    return False, comparisons


baseline = tuple(range(100))
mutant = baseline[::-1]
assert set(baseline) == set(mutant)
for query in range(-1, 101):
    assert contains_with_cost(baseline, query)[0] == contains_with_cost(mutant, query)[0]

queries = (0, 99)
base_cost = tuple(contains_with_cost(baseline, q)[1] for q in queries)
mut_cost = tuple(contains_with_cost(mutant, q)[1] for q in queries)
assert base_cost == (1, 100) and mut_cost == (100, 1)
print(f'Identical membership semantics; exact comparisons for queries {queries}:')
print(f'baseline={base_cost}, mutant={mut_cost}')


def mean_cost(costs, weights):
    return Fraction(sum(c * w for c, w in zip(costs, weights)), sum(weights))


ratios = []
for weights in ((99, 1), (1, 1), (1, 99)):
    assert all(w > 0 for w in weights)
    base_mean = mean_cost(base_cost, weights)
    mut_mean = mean_cost(mut_cost, weights)
    ratio = mut_mean / base_mean
    ratios.append(ratio)
    print(f'weights={weights}: baseline mean={base_mean}, mutant mean={mut_mean}, mutant/baseline={ratio}, at least 2x slower={ratio >= 2}')

assert ratios == [Fraction(9901, 199), Fraction(1), Fraction(199, 9901)]
assert ratios[0] > 2 and ratios[2] < Fraction(1, 2)
print('Same programs, query support, and exact cost table; workload weights alone reverse the verdict.')
