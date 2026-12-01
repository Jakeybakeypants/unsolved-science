from fractions import Fraction as Q


def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)) for i in range(2))


def main():
    # A(t) = (1-t)L + tR, with 0 <= t <= 1.
    s = Q(3, 2)
    z = Q(0)
    left = ((z, s), (z, z))
    right = ((z, z), (s, z))

    # A(t)^2 = q(t) I, where q(t) = s^2 t(1-t).
    # Compare polynomial coefficients in ascending degree.
    q = (z, s * s, -s * s)
    upper = s * s / 4
    gap = (upper - q[0], -q[1], -q[2])
    assert gap == (s * s / 4, -s * s, s * s)
    assert q[0] + q[1] / 2 + q[2] / 4 == upper
    assert upper == Q(9, 16) < 1
    print(f'Frozen family: {upper} - q(t) = {s*s}*(t-1/2)^2')
    print(f'Frozen family: max squared spectral radius = {upper}; every frozen system is Schur stable')

    # Starting at e1, apply R then L, and repeat this two-step sequence.
    product = mul(left, right)
    growth = product[0][0]
    assert product == ((Q(9, 4), z), (z, z))
    assert growth > 1
    print(f'Switched family: L*R = diag({growth}, 0); e1 grows by {growth} every two steps')
    print(f'After 20 switched steps, the first coordinate is exactly {growth**10}')
    print('The frozen claim is exactly true; the arbitrary-switching claim is exactly false for the same family.')


if __name__ == '__main__':
    main()
