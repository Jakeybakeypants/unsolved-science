def cohomology(degrees, twist):
    # On P1, h0(O(k)) = max(k + 1, 0) and h1(O(k)) = max(-k - 1, 0).
    shifted = [degree + twist for degree in degrees]
    return (sum(max(k + 1, 0) for k in shifted),
            sum(max(-k - 1, 0) for k in shifted))


def invariants(degrees):
    # Rank and c1 determine the full Chern data on P1.
    # The last two entries are the coefficients of chi(E(t)).
    rank = len(degrees)
    c1 = sum(degrees)
    return rank, c1, rank, rank + c1


def audit(panel, gap):
    n = 1 + max(abs(t) for t in panel)
    a = (n, n + 2 * gap, -2 * n - 2 * gap)
    b = (n + gap, n + gap, -2 * n - 2 * gap)
    assert invariants(a) == invariants(b)
    records_a = [cohomology(a, t) for t in panel]
    records_b = [cohomology(b, t) for t in panel]
    assert records_a == records_b
    witness = -n - gap - 1
    assert witness not in panel
    wa, wb = cohomology(a, witness), cohomology(b, witness)
    assert wa[0] == gap and wb[0] == 0
    assert wa[0] - wa[1] == wb[0] - wb[1]
    print(f'Splitting degrees: A={a}, B={b}')
    print(f'Shared (rank, c1, Euler slope, Euler intercept): {invariants(a)}')
    print(f'Exact sampled cohomology: {len(panel)} of {len(panel)} twists match')
    print(f'At twist {witness}, (h0, h1) is {wa} versus {wb}')
    print(f'Isomorphism is impossible: twisted h0 differs by {gap}.')


if __name__ == '__main__':
    audit(range(-100, 101), 37)
