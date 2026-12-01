from fractions import Fraction


def reduced(terms):
    # Reduce modulo c*c + s*s - 1 by replacing c*c with 1 - s*s.
    pending = list(terms)
    out = {}
    while pending:
        a, i, j = pending.pop()
        if i >= 2:
            pending.extend(((a, i - 2, j), (-a, i - 2, j + 2)))
        else:
            out[i, j] = out.get((i, j), 0) + a
    return {key: value for key, value in out.items() if value}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def main():
    # F(x,y) = (c cos(mx), c sin(mx), s cos(kx), s sin(kx)).
    # Both coordinates are periodic modulo 2*pi; c = cos(y), s = sin(y).
    m, k = 4, 1
    M, K = m * m, k * k
    # The induced metric is E dx^2 + dy^2 with E = M*c*c + K*s*s.
    # Since F_yy = -F, E*(Delta F + 2*F) = F_xx + E*F + E_y*F_y/2.
    # Strip off the unit direction in each two-coordinate block.
    first = reduced([(-M, 1, 0), (M, 3, 0), (K, 1, 2), (M - K, 1, 2)])
    second = reduced([(-K, 0, 1), (M, 2, 1), (K, 0, 3), (K - M, 2, 1)])
    unit = reduced([(1, 2, 0), (1, 0, 2), (-1, 0, 0)])
    assert not first and not second and not unit and min(M, K) > 0
    print('Exact sphere residual and both minimality residuals:', unit, first, second)
    print(f'Global metric determinant lies in [{min(M, K)}, {max(M, K)}]')

    # At y=0, evaluate exactly at x=q*pi/2 using integer quarter turns.
    turns = ((1, 0), (0, 1), (-1, 0), (0, -1))

    def sheet(q):
        a, b = turns[(m * q) % 4]
        u, v = turns[(k * q) % 4]
        return (a, b, 0, 0), (-m * b, m * a, 0, 0), (0, 0, u, v)

    p, dx, dy0 = sheet(0)
    q, dx1, dy1 = sheet(1)
    assert p == q and dx == dx1
    gram = dot(dx, dx) * dot(dy0, dy0) * dot(dy1, dy1)
    assert dot(dx, dy0) == dot(dx, dy1) == dot(dy0, dy1) == 0 and gram > 0
    print('Distinct torus inputs (0,0) and (pi/2,0) have common image:', p)
    print('Combined tangent Gram determinant:', gram, '(two distinct tangent planes)')

    # At y=0 and pi/2, E_y vanishes and Gaussian curvature is -E_yy/(2*E).
    g0 = Fraction(M - K, M)
    g1 = Fraction(K - M, K)
    assert g0 != g1 and g0 != 0 and g1 != 0
    print('Exact Gaussian curvatures at y=0 and y=pi/2:', g0, g1)
    print('Exact local minimality and regularity do not certify an embedded Clifford torus.')


if __name__ == '__main__':
    main()
