from fractions import Fraction as Q
from math import prod


def main():
    nodes = tuple(Q(1, 2**d) for d in range(4))
    strength = Q(1, 4 * len(nodes))
    cutoff = Q(1, 4)

    def spacing(x, lifted):
        return x + strength * prod((x - a)**2 for a in nodes) if lifted else x

    def count(x, lifted):
        return cutoff // spacing(x, lifted)

    # Each factor of P(x) = product(x - a) has absolute value at most 1.
    # Thus |P| <= 1 and |P'| <= len(nodes) on the whole interval [0, 1].
    slope_lower = 1 - 2 * len(nodes) * strength
    assert slope_lower == Q(1, 2)
    for d, x in enumerate(nodes):
        assert spacing(x, False) == spacing(x, True)
        assert count(x, False) == count(x, True)
        print(f'd={d}: every mass level agrees exactly; spacing={x}')

    # With metric ds^2 = dx^2/x^2, x = 2^(-d) is at distance d*log(2).
    # The endpoint x=0 is infinitely far away. Polynomial continuity gives
    # the two limiting spacings exactly, and the slope bound is global.
    floor = spacing(Q(0), True)
    assert spacing(Q(0), False) == 0 and floor == Q(1, 65536)
    ceiling = cutoff // floor - 1
    x = Q(1, 2**40)
    good_count, lifted_count = count(x, False), count(x, True)
    assert (good_count, lifted_count) == (2**38, 16383)
    assert lifted_count == ceiling
    print(f'Infinite-distance spacings: exponential=0, lifted={floor}')
    print(f'At d=40, levels at or below {cutoff}: exponential={good_count}, lifted={lifted_count}')
    print(f'Global lifted count ceiling at finite distance: {ceiling}; exponential count diverges')


if __name__ == '__main__':
    main()
