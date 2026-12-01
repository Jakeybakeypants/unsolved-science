from fractions import Fraction as Q


def doubling(x):
    return (2 * x) % 1


def modified(x, n):
    b = Q(2, 3 * n)
    if x <= b:
        return x
    if x < Q(1, n):
        return 4 * x - 3 * b
    return doubling(x)


def circle_distance(x, y):
    d = abs(x - y)
    return min(d, 1 - d)


def audit(n):
    grid = [Q(k, n) for k in range(n)]
    # One-step agreement on an invariant grid implies agreement at every time.
    for x in grid:
        y = doubling(x)
        assert (y * n).denominator == 1
        assert modified(x, n) == y

    # Every grid pair is represented by its difference modulo n.
    horizon = n.bit_length()
    powers = [pow(2, t, n) for t in range(horizon + 1)]
    worst = min(max(min(r, n - r) for r in (p * k % n for p in powers))
                for k in range(1, n))
    score = Q(worst, n)
    delta = Q(1, 5)
    assert score > delta
    print(f'n={n}: all orbit traces agree; exact minimum over distinct grid pairs of maximum distance for t=0 through {horizon}: {score} > {delta}; both pass')

    b = Q(2, 3 * n)
    for k in (1, 10, 1000000):
        x, y = Q(0), b / k
        assert modified(x, n) == x and modified(y, n) == y
        assert 0 < circle_distance(x, y) < delta
        print(f'  off-grid fixed pair: distance {circle_distance(x, y)} at every time')
    print(f'  The modified map is the identity on [0, {b}], so no positive expansivity constant exists.')


if __name__ == '__main__':
    print('Exact-arithmetic counterexample to a finite-orbit check, not a test of a deployed adapter.')
    for n in (31, 127, 257):
        audit(n)
