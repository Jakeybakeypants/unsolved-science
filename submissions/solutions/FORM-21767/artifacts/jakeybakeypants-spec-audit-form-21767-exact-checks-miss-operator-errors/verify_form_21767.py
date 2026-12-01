from math import comb


def dyck_count(m, n):
    counts = [[0] * (n + 1) for _ in range(m + 1)]
    counts[0][0] = 1
    for x in range(m + 1):
        for y in range(n + 1):
            if m * y < n * x or (x == 0 and y == 0):
                continue
            counts[x][y] = (counts[x - 1][y] if x else 0) + (counts[x][y - 1] if y else 0)
    return counts[m][n]


def candidate_scalar(m, n, cutoff):
    # On the space spanned by rectangular Dyck paths, use I plus the
    # projection onto all spaces whose size m + n exceeds the cutoff.
    return 1 + int(m + n > cutoff)


def main():
    cutoff = 18
    rectangles_checked = 0
    basis_vectors_checked = 0
    for m in range(1, cutoff):
        for n in range(1, cutoff - m + 1):
            assert candidate_scalar(m, n, cutoff) == 1
            rectangles_checked += 1
            basis_vectors_checked += dyck_count(m, n)

    m, n = 9, 10
    assert m + n == cutoff + 1
    dimension = dyck_count(m, n)
    assert dimension == comb(m + n, m) // (m + n) == 4862
    scalar = candidate_scalar(m, n, cutoff)
    assert scalar == 2
    trace_gap = (scalar - 1) * dimension
    assert trace_gap == 4862
    print(f'Exact matrix agreement on {rectangles_checked} rectangles and {basis_vectors_checked} basis vectors for m+n <= {cutoff}')
    print(f'At ({m}, {n}) the matrices differ on all {dimension} basis vectors')
    print(f'Identity trace = {dimension}, candidate trace = {scalar * dimension}, exact gap = {trace_gap}')


if __name__ == '__main__':
    main()
