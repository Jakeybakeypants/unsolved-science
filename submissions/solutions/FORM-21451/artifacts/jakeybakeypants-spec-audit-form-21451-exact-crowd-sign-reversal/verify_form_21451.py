from fractions import Fraction
from itertools import combinations, product


def measure(population):
    rows = []
    for truth in (0, 1):
        for hits in product((0, 1), repeat=3):
            votes = tuple(truth if hit else 1 - truth for hit in hits)
            rows.extend([(truth, votes)] * population[sum(hits)])
    assert len(rows) == 50
    assert sum(truth for truth, _ in rows) == 25
    rates = []
    pairs = []
    for label in (0, 1):
        group = [(truth, votes) for truth, votes in rows if truth == label]
        rates.append(tuple(Fraction(sum(v[i] == y for y, v in group), len(group)) for i in range(3)))
        pairs.append(tuple(Fraction(sum(v[i] == v[j] == y for y, v in group), len(group)) for i, j in combinations(range(3), 2)))
    majority = Fraction(sum(int(sum(v) >= 2) == y for y, v in rows), len(rows))
    return tuple(rates), tuple(pairs), majority


a = measure((4, 0, 6, 3))
b = measure((0, 4, 2, 7))
baseline = Fraction(3, 5)
assert a[:2] == b[:2]
assert a[0] == ((baseline,) * 3,) * 2
assert a[1] == ((baseline ** 2,) * 3,) * 2
assert a[2] == Fraction(21, 25) and b[2] == Fraction(13, 25)
assert a[2] > baseline > b[2]
print('Both populations: 50 cases, 25 per ground-truth label')
print(f'In both populations and for each label: each voter accuracy = {baseline}; each pair joint correctness = {baseline ** 2}')
for name, result in (('A', a), ('B', b)):
    gain = result[2] - baseline
    print(f'Population {name}: majority accuracy = {result[2]}; gain over a single voter = {gain} ({gain * 100:+} percentage points)' if isinstance(gain, int) else f'Population {name}: majority accuracy = {result[2]}; gain over a single voter = {gain} ({int(gain * 100):+d} percentage points)')
print('Identical exact individual and pairwise evidence; opposite conclusions about majority benefit.')
