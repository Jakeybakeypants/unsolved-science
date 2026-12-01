from fractions import Fraction
from itertools import product


def exact_moment(edges):
    partition = 0
    weighted_m2 = 0
    for spins in product((-1, 1), repeat=4):
        aligned = sum(spins[i] == spins[j] for i, j in edges)
        weight = 2 ** aligned
        partition += weight
        weighted_m2 += weight * sum(spins) ** 2
    return partition, weighted_m2, Fraction(weighted_m2, partition)


def main():
    chain = ((0, 1), (1, 2), (2, 3))
    ring = chain + ((3, 0),)
    open_claim = Fraction(176, 27)
    periodic_claim = Fraction(320, 41)
    z_open, n_open, m_open = exact_moment(chain)
    z_ring, n_ring, m_ring = exact_moment(ring)
    assert (z_open, n_open, m_open) == (54, 352, open_claim)
    assert (z_ring, n_ring, m_ring) == (82, 640, periodic_claim)
    assert m_open != periodic_claim and m_ring != open_claim
    gap = m_ring - m_open
    assert gap == Fraction(1424, 1107)
    print(f'Open boundary: Z={z_open}, weighted M^2={n_open}, E[M^2]={m_open}')
    print(f'Periodic boundary: Z={z_ring}, weighted M^2={n_ring}, E[M^2]={m_ring}')
    print(f'Each exact certificate rejects the other boundary condition; gap={gap}.')
    print('This is a specification witness, not a test of a deployed verifier or a claim about the source paper.')


if __name__ == '__main__':
    main()
