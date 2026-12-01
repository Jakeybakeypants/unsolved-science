from fractions import Fraction
from itertools import combinations


def diagonal(rows):
    return tuple(1 - row[i] for i, row in enumerate(rows))


def distance(p, q):
    return int(p[0] != q[0]) + abs(p[1] - q[1])


def main():
    # Finite certificates for the metric and diagonal argument in the audit.
    # The full index set is all infinite binary sequences, not this sample.
    k = 8
    centers = [(i, Fraction(0)) for i in range(1 << k)]
    radius = Fraction(1, 3)
    pairs = 0
    for p, q in combinations(centers, 2):
        d = distance(p, q)
        assert d == 1 and d > 2 * radius
        pairs += 1
    print(f'{len(centers)} centers, {pairs} exact pair distances of 1; radius-{radius} balls are pairwise disjoint.')

    def move(p):
        return (p[0] ^ 173, p[1] + Fraction(7, 5))

    points = [(i, Fraction(j, 3)) for i in range(16) for j in (-1, 0, 1)]
    assert move((0, Fraction(0))) == (173, Fraction(7, 5))
    for p, q in combinations(points, 2):
        assert distance(move(p), move(q)) == distance(p, q)
    print(f'Index XOR plus translation preserves all {len(points) * (len(points) - 1) // 2} sampled distances exactly.')

    n = 1024
    rows = [tuple((i >> (j % 10)) & 1 for j in range(n)) for i in range(n)]
    witness = diagonal(rows)
    assert len(set(rows)) == n
    assert all(witness[i] != row[i] for i, row in enumerate(rows))
    print(f'Diagonal witness differs from each of {n} distinct listed rows at its own coordinate. The same one-coordinate rule defeats any countable enumeration of infinite binary sequences.')


if __name__ == '__main__':
    main()
