from itertools import combinations

RELATIONS = ('precedence', 'nesting', 'crossing')


def fixture(kind, n):
    def unit(slot):
        return (4 * slot, 4 * slot + 1)

    if kind == 'precedence':
        return [(unit(2 * i), unit(2 * i + 1)) for i in range(n)]
    if kind == 'nesting':
        return [(unit(i), unit(2 * n - 1 - i)) for i in range(n)]
    if kind == 'crossing':
        return [(unit(i), unit(n + i)) for i in range(n)]
    raise ValueError(kind)


def relation(first, second):
    a, b = first
    c, d = second
    if c < a:
        a, b, c, d = c, d, a, b
    ordered = sorted((a, b, c, d))
    if any(x[1] >= y[0] for x, y in zip(ordered, ordered[1:])):
        return None
    if b < c:
        return 'precedence'
    if d < b:
        return 'nesting'
    return 'crossing'


def exact_optimum(items, allowed):
    n = len(items)
    table = {(i, j): relation(items[i], items[j]) for i, j in combinations(range(n), 2)}
    for size in range(n, 0, -1):
        for subset in combinations(range(n), size):
            if all(table[pair] in allowed for pair in combinations(subset, 2)):
                return size
    return 0


def main():
    n = 12
    fixtures = [fixture(kind, n) for kind in RELATIONS]
    for items in fixtures:
        endpoints = [x for item in items for interval in item for x in interval]
        assert len(set(endpoints)) == 4 * n
        assert all(hi - lo == 1 for item in items for lo, hi in item)
    signatures = {}
    print('Exact optima by fixture: precedence, nesting, crossing')
    for size in range(1, 4):
        for model in combinations(RELATIONS, size):
            scores = tuple(exact_optimum(items, model) for items in fixtures)
            assert scores == tuple(n if kind in model else 1 for kind in RELATIONS)
            signatures[model] = scores
            print(f'{model}: {scores}')
    assert len(set(signatures.values())) == 7
    with_nesting = signatures[('nesting', 'crossing')][1]
    without_nesting = signatures[('precedence', 'crossing')][1]
    assert (with_nesting, without_nesting) == (12, 1)
    print(f'Same nesting input, threshold {n}: YES with nesting plus crossing; NO with precedence plus crossing')
    print(f'Exact optimum ratio: {with_nesting}/{without_nesting}')


if __name__ == '__main__':
    main()
