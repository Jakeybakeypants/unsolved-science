from fractions import Fraction


def denominator(n):
    return 2 ** (n + 3)


def interval(n, j):
    d = denominator(n)
    assert 0 <= j <= d
    return Fraction(j - 1, d), Fraction(j + 1, d)


def audit_grid(size):
    grid = [Fraction(i, size - 1) for i in range(size)]
    chosen = []
    for n, x in enumerate(grid):
        d = denominator(n)
        j = int(x * d)
        lo, hi = interval(n, j)
        assert lo < x < hi
        chosen.append((lo, hi))
    hits = sum(any(lo < x < hi for lo, hi in chosen) for x in grid)
    assert hits == size
    prefix_cap = sum((Fraction(2, denominator(n)) for n in range(size)), Fraction(0))
    tail_cap = Fraction(1, 2 ** (size + 1))
    assert prefix_cap + tail_cap == Fraction(1, 2)
    print(f'Exact grid score: {hits}/{size}; prefix length cap: {prefix_cap}; infinite tail cap: {tail_cap}')


def main():
    print('Cover n uses all centers j/d, 0 <= j <= d, with radius 1/d and d = 2^(n+3).')
    print('Adjacent open intervals overlap, and the endpoint centers cover 0 and 1.')
    for size in (5, 17, 65):
        audit_grid(size)
    print('For ANY one-per-cover selection, countable subadditivity bounds continuum coverage by 1/2.')
    print('Thus every such selection misses measure at least 1/2 despite perfect exact grid scores.')


if __name__ == '__main__':
    main()
