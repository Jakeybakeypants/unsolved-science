def multiply(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def value(poly, x):
    result = 0
    for coefficient in reversed(poly):
        result = result * x + coefficient
    return result


def divide_monic(poly, divisor):
    assert divisor[-1] == 1
    remainder = poly.copy()
    quotient = [0] * max(0, len(poly) - len(divisor) + 1)
    while len(remainder) >= len(divisor):
        offset = len(remainder) - len(divisor)
        leading = remainder[-1]
        quotient[offset] = leading
        for j, coefficient in enumerate(divisor):
            remainder[offset + j] -= leading * coefficient
        while remainder and remainder[-1] == 0:
            remainder.pop()
    return quotient, remainder


def order_at_root(poly, root):
    order = 0
    while True:
        quotient, remainder = divide_monic(poly, [-root, 1])
        if remainder:
            return order
        poly = quotient
        order += 1


def main():
    f = multiply([0, 1], [-1, 1])
    for exponent in (1, 8, 64):
        poly = [1]
        for _ in range(exponent):
            poly = multiply(poly, f)
        roots = (0, 1)
        assert all(value(poly, root) == 0 for root in roots)
        orders = [order_at_root(poly, root) for root in roots]
        assert poly[-1] == 1 and orders == [exponent, exponent]
        degree = len(poly) - 1
        assert sum(orders) == degree
        # The two coprime linear factors exhaust the degree, so there are no other roots.
        # Monic division gives a unique quotient-ring representative of degree below degree.
        basis = [[0] * i + [1] for i in range(degree)]
        assert all(divide_monic(term, poly) == ([], term) for term in basis)
        assert len(basis) == 2 * exponent
        print(f'exponent={exponent}: exact distinct geometric points={len(roots)}, exact root orders={orders}, exact quotient dimension={len(basis)}')
    print('All three inputs have the same exact geometric point set, but their scheme lengths are 2, 16, and 128.')
    print('This reproduces the mathematical ambiguity, not acceptance by a deployed verifier.')


if __name__ == '__main__':
    main()
