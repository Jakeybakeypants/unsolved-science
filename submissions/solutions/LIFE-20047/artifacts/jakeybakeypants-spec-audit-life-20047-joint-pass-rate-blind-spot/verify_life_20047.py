from collections import Counter
from itertools import combinations, product


def make_population(failure_parity):
    rows = [(1, 1, 1)] * 940
    for row in product((0, 1), repeat=3):
        if row.count(0) % 2 == failure_parity:
            rows.extend([row] * 15)
    return rows


def tables(rows, order):
    return {
        cols: Counter(tuple(row[i] for i in cols) for row in rows)
        for cols in combinations(range(3), order)
    }


a, b = make_population(0), make_population(1)
assert len(a) == len(b) == 1000
for order in (1, 2):
    left, right = tables(a, order), tables(b, order)
    assert left == right
    for cols, counts in left.items():
        print(f'Attributes {cols}: identical counts {dict(sorted(counts.items()))}')

threshold = 950
for name, rows, expected in (('A', a, 955), ('B', b, 940)):
    marginal = [sum(row[i] for row in rows) for i in range(3)]
    joint = rows.count((1, 1, 1))
    assert marginal == [970, 970, 970]
    assert joint == expected
    print(f'{name}: each attribute passes in 970/1000 units; all three pass in {joint}/1000 ({joint / 10:.1f}%)')
    print(f'{name}: marginal-only rule passes = {min(marginal) >= threshold}; joint rule passes = {joint >= threshold}')

assert a.count((1, 1, 1)) >= threshold > b.count((1, 1, 1))
print('The same complete one- and two-attribute summaries give opposite decisions at an illustrative 95% joint threshold.')
