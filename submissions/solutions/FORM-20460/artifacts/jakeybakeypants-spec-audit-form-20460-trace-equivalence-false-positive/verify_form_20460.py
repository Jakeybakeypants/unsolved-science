from functools import cache
from itertools import product

ZERO = ('zero',)


def prefix(label, term=ZERO):
    return ('prefix', label, term)


def choice(left, right):
    return ('choice', left, right)


def parallel(left, right):
    return ('parallel', left, right)


@cache
def moves(term):
    kind = term[0]
    if kind == 'zero':
        return frozenset()
    if kind == 'prefix':
        return frozenset({(term[1], term[2])})
    left, right = term[1:]
    if kind == 'choice':
        return moves(left) | moves(right)
    assert kind == 'parallel'
    return (frozenset((a, parallel(t, right)) for a, t in moves(left))
            | frozenset((a, parallel(left, t)) for a, t in moves(right)))


@cache
def traces(term):
    return frozenset({''}) | frozenset(
        a + word for a, target in moves(term) for word in traces(target))


def trace_mask(term):
    mask = 0
    for word in traces(term):
        index = 1
        for a in word:
            index = 4 * index + {'a': 1, 'b': 2, 'c': 3}[a]
        mask |= 1 << index
    return mask


@cache
def bisim_signature(term):
    # On acyclic transition systems this is the exact strong bisimulation class.
    return frozenset((a, bisim_signature(target)) for a, target in moves(term))


def equation(x, y, z):
    return parallel(x, choice(y, z)), choice(parallel(x, y), parallel(x, z))


def offers_after_a(term):
    return sorted({''.join(sorted({label for label, _ in moves(target)}))
                   for a, target in moves(term) if a == 'a'})


def main():
    a, b, c = (prefix(label) for label in 'abc')
    terms = (ZERO, a, b, c, choice(a, b), choice(a, c), choice(b, c))
    total = trace_matches = bisim_failures = 0
    for x, y, z in product(terms, repeat=3):
        left, right = equation(x, y, z)
        total += 1
        trace_matches += trace_mask(left) == trace_mask(right)
        bisim_failures += bisim_signature(left) != bisim_signature(right)
    left, right = equation(a, b, c)
    assert total == trace_matches == 343
    assert trace_mask(left) == trace_mask(right)
    assert len(traces(left)) == len(traces(right)) == 8
    assert bisim_signature(left) != bisim_signature(right)
    assert offers_after_a(left) == ['bc']
    assert offers_after_a(right) == ['b', 'c']
    print(f'Exact trace bitmasks agree on {trace_matches}/{total} closed substitutions.')
    print(f'Exact strong bisimulation rejects {bisim_failures}/{total} of those substitutions.')
    print(f'Witness: {len(traces(left))} traces per side; shared integer mask = {trace_mask(left)}.')
    print('Enabled actions after one a step on the left:', offers_after_a(left))
    print('Enabled actions after one a step on the right:', offers_after_a(right))
    print('The left can retain both b and c after a; no matching right successor can.')


if __name__ == '__main__':
    main()
