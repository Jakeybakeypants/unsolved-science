from math import lcm


def power_index(exponent, first, period):
    if exponent < first:
        return exponent
    return first + (exponent - first) % period


def verify_bound(n):
    exponent = lcm(*range(1, n + 1))
    checked = 0
    # For any element in a semigroup of size at most n, two of its
    # first n + 1 positive powers agree. If their indices are first
    # and first + period, all later powers reduce by that period.
    for first in range(1, n + 1):
        for period in range(1, n + 2 - first):
            left = power_index(exponent, first, period)
            right = power_index(2 * exponent, first, period)
            assert left == right
            checked += 1
    assert checked == n * (n + 1) // 2

    # Addition modulo n + 1 is a semigroup; test its full table.
    size = n + 1
    table = [[(a + b) % size for b in range(size)] for a in range(size)]
    assert all(table[table[a][b]][c] == table[a][table[b][c]]
               for a in range(size) for b in range(size) for c in range(size))
    # Under additive notation, the k-th semigroup power of 1 is k mod size.
    left, right = exponent % size, (2 * exponent) % size
    assert left != right
    print(f'N={n}, L={exponent}: {checked}/{checked} exact power-cycle cases pass')
    print(f'  Size {size}: all {size ** 3} associativity checks pass, but element 1 gives {left} != {right}')


if __name__ == '__main__':
    for bound in (6, 10, 16, 30):
        verify_bound(bound)
    print('Bounded identity verified exactly; unbounded identity refuted exactly in every case.')
