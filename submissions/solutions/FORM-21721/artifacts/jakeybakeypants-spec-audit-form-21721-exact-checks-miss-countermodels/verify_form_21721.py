from itertools import product


def is_bck(t):
    n = len(t)
    for x in range(n):
        if t[x][x] != 0 or t[0][x] != 0 or t[x][0] != x:
            return False
        for y in range(n):
            xy = t[x][y]
            if x != y and xy == 0 and t[y][x] == 0:
                return False
            if t[t[x][xy]][y] != 0:
                return False
            for z in range(n):
                if t[t[xy][t[x][z]]][t[z][y]] != 0:
                    return False
    return True


def tables(n):
    # Normalize the distinguished zero to label 0. The BCK laws fix
    # its row, its column, and the diagonal, leaving these slots.
    slots = [(x, y) for x in range(1, n) for y in range(1, n) if x != y]
    t = [[0] * n for _ in range(n)]
    for x in range(n):
        t[x][0] = x
    for values in product(range(n), repeat=len(slots)):
        for (x, y), value in zip(slots, values):
            t[x][y] = value
        yield t


def iterate(t, x, y, steps):
    for _ in range(steps):
        x = t[x][y]
    return x


def chain(n):
    return [[max(0, x - y) for y in range(n)] for x in range(n)]


def main():
    cutoff = 4
    k = cutoff - 1
    total_pairs = 0
    for n in range(1, cutoff + 1):
        candidates = valid = failures = 0
        for t in tables(n):
            candidates += 1
            if not is_bck(t):
                continue
            valid += 1
            for x, y in product(range(n), repeat=2):
                a = iterate(t, x, y, k)
                failures += int(a != t[a][y])
        pairs = valid * n * n
        total_pairs += pairs
        print(f'Size {n}: {candidates} tables enumerated, {valid} BCK tables, {pairs} pairs, {failures} identity failures')
        assert valid > 0 and failures == 0
    t = chain(cutoff + 1)
    assert is_bck(t)
    x, y = cutoff, 1
    lhs = iterate(t, x, y, k)
    rhs = iterate(t, x, y, k + 1)
    assert (lhs, rhs) == (1, 0)
    print(f'Exact exhaustive check: zero failures across {total_pairs} pairs through size {cutoff}')
    print(f'Exact countermodel: size {len(t)}, x={x}, y={y}, R_{k}={lhs}, R_{k + 1}={rhs}')
    for bound in (2, 8, 32):
        t = chain(bound + 1)
        assert is_bck(t)
        lhs = iterate(t, bound, 1, bound - 1)
        rhs = iterate(t, bound, 1, bound)
        assert (lhs, rhs) == (1, 0)
        print(f'Cutoff {bound}: size-{bound + 1} BCK countermodel has sides {lhs} and {rhs}')


if __name__ == '__main__':
    main()
