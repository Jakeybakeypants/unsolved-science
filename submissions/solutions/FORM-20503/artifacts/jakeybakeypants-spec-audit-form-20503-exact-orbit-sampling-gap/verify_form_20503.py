from fractions import Fraction as Q


def identity(point):
    return point


def inverse_interval(symbol, interval):
    lo, hi = interval
    if symbol == 'L':
        return lo / 2, hi / 2
    return 1 - hi / 2, 1 - lo / 2


def run_interval(symbol, depth):
    interval = Q(0), Q(1)
    for _ in range(depth):
        interval = inverse_interval(symbol, interval)
    return interval


def main():
    grid = [Q(i, 256) for i in range(257)]
    a, b = grid[128], grid[129]
    c = (a + b) / 2
    width = c - a

    def hidden_tent(point):
        x, y = point
        if y <= a or y >= b:
            return point
        if y <= c:
            return x, a + 2 * min(y - a, c - y)
        return x, a + (b - a) * (y - c) / (b - c)

    queries = 0
    for i in range(17):
        for y in grid:
            p = q = (Q(i, 16), y)
            for _ in range(16):
                p, q = identity(p), hidden_tent(q)
                assert p == q
                queries += 1
    x = Q(1, 2)
    assert hidden_tent((x, a)) == (x, a)
    assert hidden_tent((x, (a + c) / 2)) == (x, c)
    assert hidden_tent((x, c)) == (x, a)
    print(f'Identical exact orbit outputs: {queries}; invariant tent width: {width}')

    threshold = width / 3
    rlo, rhi = run_interval('R', 2)
    assert (rlo, rhi) == (Q(1, 2), Q(3, 4))
    assert width * rlo > threshold
    for depth in (2, 8, 32):
        lo, hi = run_interval('L', depth)
        assert lo == 0 and hi == Q(1, 2**depth)
    assert width * run_interval('L', 2)[1] < threshold

    # An infinite alternating itinerary exists by nested inverse intervals.
    # Each inverse branch halves interval length. Only block lengths are stored.
    n = 0
    for k in range(1, 9):
        block = 2**(2**k)
        previous = n
        n += block
        exceptional = Q(previous + 1, n)
        if k >= 4:
            bits = 2**(k - 1) - 2
            assert exceptional < Q(1, 2**bits)
            if k % 2:
                print(f'End of L block {k}: fraction below {threshold} > 1 - 2^(-{bits})')
            else:
                print(f'End of R block {k}: fraction below {threshold} < 2^(-{bits})')

    # For every fixed depth d, the same bound uses previous + d - 1.
    # It tends to zero since n is at least 2**(2**k) and previous is at most
    # (k - 1) times 2**(2**(k - 1)). Thus every positive threshold has
    # upper visit density one, while the printed threshold has lower zero.
    print('Identity: every pair has constant distance, so lower and upper densities agree.')
    print('Hidden tent: DC1 by the infinite block bounds; the exact sampled outputs cannot distinguish the maps.')


if __name__ == '__main__':
    main()
