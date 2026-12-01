from fractions import Fraction


def main():
    d = 3
    pairs = [(i, j) for i in range(d) for j in range(d)]
    size = len(pairs)
    index = {pair: a for a, pair in enumerate(pairs)}
    swap = [[int(i == l and j == k) for k, l in pairs] for i, j in pairs]
    for a in range(size):
        for b in range(size):
            assert swap[a][b] == swap[b][a]
            assert sum(swap[a][c] * swap[c][b] for c in range(size)) == int(a == b)

    # The swap is a symmetric involution, so 5I - 2F has eigenvalues 3 or 7.
    numerator = [[5 * int(a == b) - 2 * swap[a][b] for b in range(size)] for a in range(size)]
    denominator = sum(numerator[a][a] for a in range(size))
    assert denominator == 39
    pt = [[numerator[index[i, l]][index[k, j]] for k, l in pairs] for i, j in pairs]
    omega = [int(i == j) for i, j in pairs]
    for a in range(size):
        for b in range(size):
            assert pt[a][b] == 5 * int(a == b) - 2 * omega[a] * omega[b]

    def rayleigh(v):
        return Fraction(sum(v[a] * pt[a][b] * v[b] for a in range(size) for b in range(size)), denominator * sum(x * x for x in v))

    # For complex coefficient matrix A and P projecting onto its column space,
    # PA = A gives |tr A|^2 = |tr(P* A)|^2 <= rank(A) ||A||_F^2.
    # Thus squared overlap with omega is at most 2 for normalized rank-two vectors.
    # The normalized vector proportional to |00> + |11> attains that bound.
    rank_two_vector = [int(i == j and i < 2) for i, j in pairs]
    unrestricted_min = Fraction(5 - 2 * d, denominator)
    rank_two_min = Fraction(5 - 2 * 2, denominator)
    assert rayleigh(omega) == unrestricted_min == Fraction(-1, 39)
    assert rayleigh(rank_two_vector) == rank_two_min == Fraction(1, 39)
    assert unrestricted_min < 0 < rank_two_min
    print('Exact unrestricted partial-transpose minimum:', unrestricted_min)
    print('Exact Schmidt-rank-at-most-two minimum:', rank_two_min)
    print('Negative partial transpose:', unrestricted_min < 0)
    print('One-copy distillation witness exists:', rank_two_min < 0)
    print('All-copy undistillability: not certified by the one-copy calculation')


if __name__ == '__main__':
    main()
