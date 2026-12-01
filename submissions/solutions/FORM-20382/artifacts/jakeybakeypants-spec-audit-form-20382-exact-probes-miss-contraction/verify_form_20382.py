from fractions import Fraction as Q


def metric(x, y, t):
    return t / (t + abs(x - y))


def phi(s):
    return 2 * s / (1 + s)


def good(x):
    return x / 2


def main():
    grid = [Q(i, 64) for i in range(65)]
    times = (Q(1, 4), Q(1), Q(4))
    a, b = grid[32], grid[33]
    c = (a + b) / 2

    def bad(x):
        if x <= a or x >= b:
            return good(x)
        if x <= c:
            return good(a) + (c - good(a)) * (x - a) / (c - a)
        return c + (good(b) - c) * (x - c) / (b - c)

    good_values = [good(x) for x in grid]
    bad_values = [bad(x) for x in grid]
    assert good_values == bad_values
    assert [x for x, y in zip(grid, bad_values) if x == y] == [Q(0)]
    checks = 0
    for i, x in enumerate(grid):
        for j, y in enumerate(grid):
            for t in times:
                rhs = phi(metric(x, y, t))
                assert metric(good_values[i], good_values[j], t) == rhs
                assert metric(bad_values[i], bad_values[j], t) == rhs
                checks += 1

    t = c
    lhs = metric(bad(Q(0)), bad(c), t)
    rhs = phi(metric(Q(0), c, t))
    assert bad(Q(0)) == 0 and bad(c) == c and good(c) != c
    assert metric(good(Q(0)), good(c), t) == rhs
    assert rhs - lhs == Q(1, 6)
    print(f'Identical map values at {len(grid)} points; both pass {checks} exact contraction checks.')
    print(f'Only sampled fixed point: 0. Second fixed point of the bad map: {c}.')
    print(f'At x=0, y=t={c}: bad left side {lhs}, required {rhs}, exact shortfall {rhs - lhs}.')


if __name__ == '__main__':
    main()
