from fractions import Fraction


def mean_squared_overlap(n, k, periodic):
    # Open Ising chain with signed bonds and missing bonds. Two replicas
    # are independent uniform ground states of the same disorder sample.
    # The squared spin correlation is one iff the path has no missing bond.
    r = Fraction(k - 1, k)
    path_connected = Fraction(1)
    total = Fraction(n)
    for d in range(1, n):
        if not periodic or d <= k:
            path_connected *= r
        total += 2 * (n - d) * path_connected
    return total / (n * n)


def main():
    k = 16
    # IID versus a repeated template of k IID bond-presence indicators.
    # Any contiguous window of at most k bonds uses distinct template slots.
    # Both models assign independent fair signs to present bonds.
    for n in range(1, k + 2):
        iid = mean_squared_overlap(n, k, False)
        periodic = mean_squared_overlap(n, k, True)
        assert iid == periodic
    print(f'Exact agreement for every open chain of 1 through {k + 1} spins')
    print(f'Shared mean squared overlap at {k + 1} spins: {iid}')
    assert mean_squared_overlap(k + 2, k, True) > mean_squared_overlap(k + 2, k, False)

    n = 1024
    iid = mean_squared_overlap(n, k, False)
    periodic = mean_squared_overlap(n, k, True)
    # IID geometric tail bounds the mean by (2*k-1)/n.
    # In the periodic model the pair term is constant for distances >= k,
    # so the finitely many shorter distances contribute only O(1/n).
    periodic_limit = Fraction(k - 1, k) ** k
    assert iid < Fraction(2 * k - 1, n)
    assert periodic > periodic_limit > Fraction(1, 3)
    assert periodic - iid > Fraction(3, 10)
    print(f'At {n} spins: IID={float(iid):.6f}, periodic={float(periodic):.6f}')
    print(f'Thermodynamic limits: IID=0, periodic={periodic_limit} ({float(periodic_limit):.6f})')
    print('Exact rational assertions passed; decimal displays are rounded.')


if __name__ == '__main__':
    main()
