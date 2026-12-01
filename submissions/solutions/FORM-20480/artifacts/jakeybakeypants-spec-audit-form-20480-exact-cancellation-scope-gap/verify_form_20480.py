def table(n, absorbing):
    def product(a, b):
        i, j = a % n, b % n
        u, v = a // n, b // n
        bit = (u | v) if absorbing else (u ^ v)
        return (i + j) % n + n * bit
    return tuple(tuple(product(a, b) for b in range(2 * n)) for a in range(2 * n))


def check_identities(t):
    size = len(t)
    for a in range(size):
        for b in range(size):
            ab = t[a][b]
            assert 0 <= ab < size and ab == t[b][a]
            for c in range(size):
                right_nested = t[a][t[b][c]]
                assert right_nested == t[ab][c]
                assert right_nested == t[c][ab]
    return size ** 3


def translations(t, multipliers):
    return tuple((t[a], tuple(row[a] for row in t)) for a in multipliers)


def failures(pairs):
    return tuple(a for a, (left, right) in enumerate(pairs)
                 if len(set(left)) < len(left) or len(set(right)) < len(right))


def main():
    n = 32
    size = 2 * n
    good = table(n, False)
    bad = table(n, True)
    triples = check_identities(good)
    assert check_identities(bad) == triples
    good_checked = translations(good, range(n))
    bad_checked = translations(bad, range(n))
    assert good_checked == bad_checked
    assert failures(good_checked) == failures(bad_checked) == ()
    assert all(good[a][b] == bad[a][b] < n for a in range(n) for b in range(n))
    good_failures = failures(translations(good, range(size)))
    bad_failures = failures(translations(bad, range(size)))
    assert good_failures == () and bad_failures == tuple(range(n, size))
    a, b, c = n, 0, n
    assert b != c and bad[a][b] == bad[a][c] == bad[b][a] == bad[c][a] == n
    print(f'Both {size}-element tables satisfy cyclic associativity on all {triples:,} ordered triples each.')
    print(f'They share a closed {n}-element cancellative subalgebra.')
    print(f'For the first {n} multipliers, both complete left and right translation vectors agree exactly.')
    print(f'That check certifies {2 * n * size ** 2:,} ordered cancellation implications on each table with no violations.')
    print(f'Full-carrier failing multipliers: cancellative table {len(good_failures)}; noncancellative table {len(bad_failures)}.')
    print(f'Exact two-sided counterexample in the second table: {a}*{b} = {a}*{c} = {b}*{a} = {c}*{a} = {n}, while {b} != {c}.')


if __name__ == '__main__':
    main()
