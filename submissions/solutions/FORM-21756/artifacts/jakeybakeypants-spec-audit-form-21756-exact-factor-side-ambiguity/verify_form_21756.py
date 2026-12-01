ZERO = (0, 0, 0, 0)
ONE = (1, 0, 0, 0)
I = (0, 1, 0, 0)
J = (0, 0, 1, 0)


def add(p, q):
    return tuple(a + b for a, b in zip(p, q))


def mul(p, q):
    a, b, c, d = p
    e, f, g, h = q
    return (
        a*e - b*f - c*g - d*h,
        a*f + b*e + c*h - d*g,
        a*g - b*h + c*e + d*f,
        a*h + b*g - c*f + d*e,
    )


def poly_mul(p, q):
    out = [ZERO] * (len(p) + len(q) - 1)
    for m, a in enumerate(p):
        for n, b in enumerate(q):
            out[m+n] = add(out[m+n], mul(a, b))
    return tuple(out)


def remainder(coeffs, q, divisor_on_right):
    r = ZERO
    for c in reversed(coeffs):
        r = add(mul(r, q) if divisor_on_right else mul(q, r), c)
    return r


def main():
    # Integer coordinates in the quaternion basis (1, i, j, k).
    # Polynomial coefficients are in increasing degree; X is central.
    p = ((0, 0, 0, -1), (0, 1, -1, 0), ONE)
    factor = ((0, 0, -1, 0), ONE)
    quotient = (I, ONE)
    cert_ok = poly_mul(quotient, factor) == p
    right = remainder(p, J, True)
    left = remainder(p, J, False)
    assert cert_ok and right == ZERO and left == (0, 0, 0, -2)
    print(f'Exact certificate P = (X+i)(X-j): {cert_ok}')
    print(f'Remainder for X-j on the right: {right}')
    print(f'Remainder for X-j on the left:  {left}')
    print(f'Left remainder squared norm: {sum(c*c for c in left)}')
    print('Thus X-j is an exact right divisor and is not a left divisor.')


if __name__ == '__main__':
    main()
