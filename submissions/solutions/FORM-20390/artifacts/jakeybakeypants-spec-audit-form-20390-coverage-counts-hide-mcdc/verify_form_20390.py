from itertools import combinations, product


def decision(row):
    a, b, c = row
    return a & b & c


def tally(values):
    values = tuple(values)
    return values.count(0), values.count(1)


def signature(suite):
    return tally(map(decision, suite)), tuple(tally(column) for column in zip(*suite))


def witnesses(suite):
    result = {}
    for left, right in combinations(suite, 2):
        changed = [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
        if len(changed) == 1 and decision(left) != decision(right):
            result[changed[0]] = (left, right)
    return result


full = ((1, 1, 1), (0, 1, 1), (1, 0, 1), (1, 1, 0), (0, 0, 0))
partial = ((1, 1, 1), (0, 1, 1), (1, 0, 1), (1, 0, 0), (0, 1, 0))
expected = ((4, 1), ((2, 3), (2, 3), (2, 3)))
assert len(set(full)) == len(set(partial)) == 5
assert signature(full) == signature(partial) == expected
assert set(witnesses(full)) == {0, 1, 2}
assert set(witnesses(partial)) == {0, 1}

print('Exact count signature for both suites (false, true):', expected)
print('Both suites: decision coverage 2/2; atomic condition coverage 6/6')
for name, suite in [('full', full), ('partial', partial)]:
    pairs = witnesses(suite)
    print(f'{name}: unique-cause MC/DC {len(pairs)}/3; witness pairs {pairs}')

matching = [suite for suite in combinations(product((0, 1), repeat=3), 5) if signature(suite) == expected]
counts = tally(int(len(witnesses(suite)) == 3) for suite in matching)
assert all(counts)
print('Exhaustive enumeration of distinct five-test suites with this signature:')
print(f'{len(matching)} matching suites; {counts[1]} satisfy full unique-cause MC/DC and {counts[0]} do not')
