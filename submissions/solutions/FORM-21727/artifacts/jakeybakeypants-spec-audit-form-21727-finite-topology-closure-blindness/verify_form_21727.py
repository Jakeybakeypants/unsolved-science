from fractions import Fraction


def interval_trace(points, center, radius):
    return sum(1 << i for i, point in enumerate(points)
               if abs(point - center) < radius)


def main():
    zero = Fraction(0)
    points = sorted({zero} | {Fraction(sign, n)
                             for sign in (-1, 1) for n in range(1, 7)})
    usual_opens = {0}
    for i, point in enumerate(points):
        radius = min(abs(point - other) for other in points if other != point) / 2
        trace = interval_trace(points, point, radius)
        assert trace == 1 << i
        usual_opens |= {mask | trace for mask in usual_opens}
    discrete_opens = set(range(1 << len(points)))
    assert usual_opens == discrete_opens
    a_trace = sum(1 << i for i, point in enumerate(points) if point > zero)
    zero_bit = 1 << points.index(zero)
    assert any(mask & zero_bit and (mask & a_trace) == 0 for mask in usual_opens)
    print(f'{len(points)} sampled points: all {len(usual_opens)} open masks agree')
    print('Zero is outside the closure of the sampled reciprocal set in both traces')

    # Every positive rational radius p/q has a reciprocal witness with n > q/p.
    # This also covers real radii, since every positive real radius contains a
    # smaller positive rational radius. The discrete neighborhood {0} misses A.
    for exponent in (0, 1, 6, 12, 30):
        radius = Fraction(1, 10 ** exponent)
        n = radius.denominator // radius.numerator + 1
        witness = Fraction(1, n)
        assert zero < witness < radius
        print(f'Usual neighborhood of radius {radius} contains A point {witness}')
    print('Full spaces differ: zero is in the usual closure of A and outside the discrete closure')


if __name__ == '__main__':
    main()
