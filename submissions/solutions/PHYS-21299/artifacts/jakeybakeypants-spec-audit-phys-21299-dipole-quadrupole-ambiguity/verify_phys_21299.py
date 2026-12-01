from collections import Counter
from fractions import Fraction
from itertools import combinations, product


def quadrupole_phase(z):
    return (z[0] - z[1] + z[2] - z[3]) % 3


def marginal(ensemble, sites):
    return Counter(tuple(z[i] for i in sites) for z in ensemble)


def mean_center_trace(phases):
    counts = Counter(phases)
    total = sum(counts.values())
    # For omega a primitive cube root, omega squared equals -1 - omega.
    # The normalized trace of omega**k times the SU(3) identity is omega**k.
    return (Fraction(counts[0] - counts[2], total),
            Fraction(counts[1] - counts[2], total))


def dipole_table(ensemble):
    return [mean_center_trace((z[i] - z[j]) % 3 for z in ensemble)
            for i, j in product(range(4), repeat=2)]


def main():
    configurations = list(product(range(3), repeat=4))
    # Each site is U_i = omega**z_i times the 3 by 3 identity.
    # These matrices are unitary and have determinant omega**(3*z_i) = 1.
    a = [z for z in configurations if quadrupole_phase(z) == 0 for _ in range(2)]
    b = [z for z in configurations if quadrupole_phase(z) != 0]
    assert len(a) == len(b) == 54
    triples = list(combinations(range(4), 3))
    assert all(marginal(a, sites) == marginal(b, sites) for sites in triples)
    da, db = dipole_table(a), dipole_table(b)
    assert da == db
    max_delta = max(abs(x[0] - y[0]) + abs(x[1] - y[1]) for x, y in zip(da, db))
    qa, wa = mean_center_trace(map(quadrupole_phase, a))
    qb, wb = mean_center_trace(map(quadrupole_phase, b))
    assert wa == wb == 0
    assert (qa, qb) == (Fraction(1), Fraction(-1, 2))
    gap = abs(qa - qb)
    print(f'Identical three-site marginal distributions: {len(triples)} of 4')
    print(f'Identical ordered dipole entries: {len(da)} of 16; maximum difference = {max_delta}')
    print(f'Four-distinct-site quadrupole: A = {qa}, B = {qb}; exact gap = {gap}')
    print(f'Any single quadrupole estimate from the shared dipole table has worst-case absolute error at least {gap / 2}')


if __name__ == '__main__':
    main()
