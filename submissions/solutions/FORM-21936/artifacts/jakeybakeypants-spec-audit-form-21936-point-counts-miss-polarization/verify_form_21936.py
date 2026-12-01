from itertools import product

P = 5
ONE = (1, 0)


def add(x, y):
    a, b = x
    c, d = y
    return ((a + c) % P, (b + d) % P)


def mul(x, y):
    a, b = x
    c, d = y
    return ((a * c + 2 * b * d) % P, (a * d + b * c) % P)


def curve_counts(degree):
    # The quadratic extension is defined by u^2 = 2.
    assert 2 not in {a * a % P for a in range(P)}
    field = list(product(range(P), range(degree))) if degree == 1 else list(product(range(P), repeat=2))
    squares = {}
    for y in field:
        value = mul(y, y)
        squares[value] = squares.get(value, 0) + 1
    e, c = 1, 2  # Points at infinity on the smooth projective models.
    for x in field:
        cube = mul(mul(x, x), x)
        e += squares.get(add(cube, ONE), 0)
        c += squares.get(add(mul(cube, cube), ONE), 0)
    return e, c


def main():
    e1, c1 = curve_counts(1)
    e2, c2 = curve_counts(2)
    assert (e1, e2, c1, c2) == (6, 36, 6, 46)
    e_trace = P + 1 - e1
    assert P**2 + 1 - e2 == e_trace**2 - 2 * P
    c_trace = P + 1 - c1
    c_power_sum_2 = P**2 + 1 - c2
    assert (c_trace**2 - c_power_sum_2) % 2 == 0
    c_middle = (c_trace**2 - c_power_sum_2) // 2
    # Newton identities and the genus-two functional equation give J(C).
    jc = (1, -c_trace, c_middle, -P * c_trace, P**2)
    # Squaring the elliptic Weil polynomial gives E x E.
    ee = (1, -2 * e_trace, e_trace**2 + 2 * P, -2 * P * e_trace, P**2)
    assert jc == ee == (1, 0, 10, 0, 25)
    print(f'E counts over F5 and F25: {e1}, {e2}')
    print(f'C counts over F5 and F25: {c1}, {c2}')
    print(f'J(C) and E x E have identical Weil polynomials: {jc}')
    print('Their abelian-variety point counts therefore agree over every finite extension of F5.')
    print('The polarized Jacobian test gives opposite answers: the canonical theta divisor of J(C) is geometrically irreducible, while the product theta divisor of E x E has two components.')


if __name__ == '__main__':
    main()
