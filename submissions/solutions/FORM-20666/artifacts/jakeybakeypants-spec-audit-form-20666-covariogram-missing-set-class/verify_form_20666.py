from collections import Counter
from fractions import Fraction


def differences(points):
    return Counter(x - y for x in points for y in points)


def normalize(points):
    left = min(points)
    return tuple(sorted(x - left for x in points))


def covariogram(counts, x, y):
    return max(0, 1 - abs(y)) * sum(
        n * max(0, 1 - abs(x - d)) for d, n in counts.items()
    )


def main():
    # Each position p denotes the unit square [p,p+1] x [0,1].
    a = tuple(3 * x for x in (0, 1, 4, 10, 12, 17))
    b = tuple(3 * x for x in (0, 1, 8, 11, 13, 17))
    ca, cb = differences(a), differences(b)
    assert ca == cb
    assert len(ca) == 31 and sum(ca.values()) == 36

    # The component centers are collinear. Any rigid congruence acts
    # on their horizontal coordinates by translation or reversal.
    assert normalize(a) != normalize(b)
    assert normalize(a) != normalize(tuple(-p for p in b))

    # Equal coefficients of the same translated square-overlap kernels
    # prove equality at every real displacement, not just at samples.
    x, y = Fraction(13, 4), Fraction(1, 2)
    value = covariogram(ca, x, y)
    assert value == covariogram(cb, x, y) == Fraction(3, 8)

    for points in (a, b):
        assert all(q - p > 1 for p, q in zip(points, points[1:]))
        area = len(points)
        hull_area = max(points) - min(points) + 1
        assert (area, hull_area) == (6, 52)

    print('Exact all-shift equality: 31 displacement coefficients agree, counting 36 ordered component pairs.')
    print(f'Exact off-grid check: g({x}, {y}) = {value} for both sets.')
    print('No rigid congruence: neither normalized center pattern nor its reversal matches.')
    print('Each set is compact and has area 6; each convex hull has area 52. Both sets are nonconvex.')


if __name__ == '__main__':
    main()
