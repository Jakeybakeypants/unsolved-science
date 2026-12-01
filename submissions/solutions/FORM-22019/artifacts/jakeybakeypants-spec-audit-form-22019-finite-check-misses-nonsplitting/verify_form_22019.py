from itertools import product


def counts(elements, mu):
    size = odd = two_torsion = odd_two_torsion = 0
    for a, b, v in elements:
        value = mu(a, b, v)
        killed_by_two = a % 2 == 0
        size += 1
        odd += value
        two_torsion += killed_by_two
        odd_two_torsion += value and killed_by_two
    return size, odd, two_torsion, odd_two_torsion


def nonsplit_mu(a, b, v):
    return a % 2


def split_mu(a, b, v):
    return (a + b) % 2


def main():
    # G = C4 x C2 x (C2)^12, with v encoding the last twelve bits.
    # H is the subgroup b = 0. Both maps are surjections and agree on H.
    n = 12
    h = list(product(range(4), (0,), range(1 << n)))
    g = list(product(range(4), range(2), range(1 << n)))
    assert all(nonsplit_mu(*x) == split_mu(*x) for x in h)
    restricted = counts(h, nonsplit_mu)
    first = counts(g, nonsplit_mu)
    second = counts(g, split_mu)
    assert restricted == (16384, 8192, 8192, 0)
    assert first == (32768, 16384, 16384, 0)
    assert second == (32768, 16384, 16384, 8192)
    a, b, v = 0, 1, 0
    assert ((2 * a) % 4, (2 * b) % 2, v ^ v) == (0, 0, 0)
    assert split_mu(a, b, v) == 1
    print('Counts: (size, mu=1, killed by doubling, both)')
    print('H, both maps agree pointwise:', restricted)
    print('G, nonsplit extension:', first)
    print('G, split extension:', second)
    print('Explicit splitting witness in the second case:', (a, b, v))
    print('Exact checks on H cannot distinguish zero from 8192 witnesses on G.')


if __name__ == '__main__':
    main()
