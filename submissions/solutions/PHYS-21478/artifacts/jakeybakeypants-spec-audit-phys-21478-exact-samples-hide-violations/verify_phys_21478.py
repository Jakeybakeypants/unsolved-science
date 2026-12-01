from fractions import Fraction as Q
from math import prod


NODES = (Q(0), Q(1, 2), Q(1))
WITNESS = Q(7, 8)


def correction(phi):
    offsets = [phi - node for node in NODES]
    value = prod(offset ** 2 for offset in offsets)
    slope = sum(
        2 * offset * prod(other ** 2 for j, other in enumerate(offsets) if j != i)
        for i, offset in enumerate(offsets)
    )
    return value, slope


def mass_and_slope(phi, scale):
    value, slope = correction(phi)
    return (1 + phi) ** 2 + scale * value, 2 * (1 + phi) + scale * slope


def margin(phi, scale):
    mass, slope = mass_and_slope(phi, scale)
    return slope ** 2 - mass ** 2


def main():
    _, witness_slope = correction(WITNESS)
    scale = -2 * (1 + WITNESS) / witness_slope
    assert scale > 0  # The correction is nonnegative throughout the interval.
    for node in NODES:
        assert mass_and_slope(node, Q(0)) == mass_and_slope(node, scale)
        assert margin(node, scale) >= 0
        print(f'phi={node}: both exact margins = {margin(node, scale)}')
    # The baseline margin factors as (1 + phi)^2 * (1 - phi) * (3 + phi).
    mass, slope = mass_and_slope(WITNESS, scale)
    assert mass > 0 and slope == 0
    assert margin(WITNESS, Q(0)) > 0 > margin(WITNESS, scale)
    print(f'phi={WITNESS}: modified mass = {mass}, modified slope = {slope}')
    print(f'phi={WITNESS}: baseline margin = {margin(WITNESS, Q(0))}, modified margin = {margin(WITNESS, scale)}')


if __name__ == '__main__':
    main()
