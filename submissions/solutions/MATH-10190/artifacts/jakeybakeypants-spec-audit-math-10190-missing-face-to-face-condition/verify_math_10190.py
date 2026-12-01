from fractions import Fraction
from math import prod


def tile(indices):
    shift = indices[1] % 2
    lower = (2 * indices[0] + shift,) + tuple(2 * i for i in indices[1:])
    return tuple((lo, lo + 2) for lo in lower)


def contains(box, point):
    return all(lo <= x <= hi for (lo, hi), x in zip(box, point))


def check(dimension):
    first = tile((0,) * dimension)
    second = tile((0, 1) + (0,) * (dimension - 2))
    contact = tuple((max(lo_a, lo_b), min(hi_a, hi_b))
                    for (lo_a, hi_a), (lo_b, hi_b) in zip(first, second))
    assert contact == ((1, 2), (2, 2)) + ((0, 2),) * (dimension - 2)
    contact_measure = prod(hi - lo for lo, hi in contact if hi > lo)
    facet_measure = 2 ** (dimension - 1)
    ratio = Fraction(contact_measure, facet_measure)
    assert ratio == Fraction(1, 2)
    left = (0, 2) + (1,) * (dimension - 2)
    right = (2, 2) + (1,) * (dimension - 2)
    midpoint = tuple(Fraction(x + y, 2) for x, y in zip(left, right))
    assert contains(first, left) and contains(first, right)
    assert contains(contact, midpoint) and contains(contact, right)
    assert not contains(contact, left)
    print(f'd={dimension}: contact measure {contact_measure}, facet measure {facet_measure}, ratio {ratio}')
    print(f'  Both endpoints {left} and {right} lie in the first cube.')
    print(f'  The contact contains their midpoint {tuple(map(str, midpoint))} and excludes the left endpoint.')


if __name__ == '__main__':
    for dimension in (2, 3, 6):
        check(dimension)
    print('The midpoint witness rules out a face, and invertible affine maps preserve the witness.')
    print('Distinct Euclidean Voronoi cells with nonempty intersection share a face exposed by their sites\' bisector.')
