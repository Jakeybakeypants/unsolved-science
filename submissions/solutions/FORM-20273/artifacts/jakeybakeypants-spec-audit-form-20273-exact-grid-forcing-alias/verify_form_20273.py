from fractions import Fraction as Q

# Positive 2*pi-periodic solutions of x'' + 1/x = h(t).
# Angles are represented in turns; derivatives are with respect to t in radians.
QUADRANTS = ((0, 1), (1, 0), (0, -1), (-1, 0))


def trig(n, turn):
    phase = 4 * n * turn
    assert phase.denominator == 1
    s, c = QUADRANTS[phase.numerator % 4]
    return Q(s), Q(c)


def residual(n, turn, forcing, candidate):
    s, c = trig(n, turn)
    # h(t) = a + d*cos(n*t), with exact period mean a.
    a, d = forcing
    h = a + d * c
    # x(t) = 1/(1 + b(t)), where b(t) = k*sin(n*t)^3.
    b = candidate * s**3
    bp = 3 * candidate * n * s**2 * c
    bpp = 3 * candidate * n**2 * (2 * s * c**2 - s**3)
    inverse_x = 1 + b
    xpp = 2 * bp**2 / inverse_x**3 - bpp / inverse_x**2
    return xpp + inverse_x - h


def main():
    constant = (Q(1), Q(0))
    cosine = (Q(0), Q(1))
    k = Q(1, 2)
    # Integral of x'' over a period is zero. A positive continuous x
    # has strictly positive mean reciprocal, so zero-mean h is impossible.
    assert constant[0] == 1 and cosine[0] == 0
    for n in (1, 8, 64):
        nodes = [Q(j, n) for j in range(n)]
        cases = ((constant, Q(0)), (cosine, Q(0)), (constant, k))
        scores = [max(abs(residual(n, t, h, x)) for t in nodes) for h, x in cases]
        assert scores == [0, 0, 0]
        between = Q(1, 4 * n)
        wrong_forcing = residual(n, between, cosine, Q(0))
        wrong_witness = residual(n, between, constant, k)
        assert wrong_forcing == 1
        assert wrong_witness == Q(2, 3) * n**2 + Q(1, 2)
        print(f'{n} nodes: exact max residuals {list(map(str, scores))}; off-grid residuals {wrong_forcing} and {wrong_witness}')
    print('Existence: h=1 has x=1; h=cos(n*t) has mean zero and no positive periodic solution.')
    print('Fixed h=1: the false witness lies in [2/3, 2] and has mean reciprocal 1 by half-wave antisymmetry.')


if __name__ == '__main__':
    main()
