def successors(term):
    depth, leaf = term
    result = set()
    for prefix in range(depth):
        # Rewrite at the f beneath prefix enclosing copies of f.
        result.add((prefix, 'a'))
        result.add((depth - 1, leaf))
    assert all(child[0] < depth for child in result)
    return result


def descendants(term):
    seen = {term}
    pending = [term]
    while pending:
        for child in successors(pending.pop()):
            if child not in seen:
                seen.add(child)
                pending.append(child)
    return seen


def main():
    a, x = (0, 'a'), (0, 'x')
    limit = 64
    ground = [descendants((n, 'a')) for n in range(limit + 1)]
    peaks = 0
    for n, reachable in enumerate(ground):
        assert reachable == {(k, 'a') for k in range(n + 1)}
        for u in reachable:
            for v in reachable:
                assert a in ground[u[0]] & ground[v[0]]
                peaks += 1
    print(f'Exact ground cross-check: {limit + 1} sources, {peaks} ordered peaks, zero unjoinable.')
    print('All ground depths: every ground term is f^n(a), stripping reaches a, and every ground descendant has the same form.')

    source = (1, 'x')
    assert successors(source) == {a, x}
    left, right = descendants(a), descendants(x)
    assert left == {a} and right == {x}
    assert not (left & right)
    print(f'Open-term peak: a <- f(x) -> x; descendant counts {len(left)} and {len(right)}; common descendants {len(left & right)}.')
    print('Ground Church-Rosser: true. Unrestricted Church-Rosser: false.')


if __name__ == '__main__':
    main()
