def multiply(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def jet(coeffs, u, v, order):
    # Exact Gaussian-integer coefficients of f(u + vi + t) modulo t**order.
    values = [(0, 0)] * order
    for c in reversed(coeffs):
        for j in range(order - 1, -1, -1):
            x, y = values[j]
            a, b = values[j - 1] if j else (c, 0)
            values[j] = (u * x - v * y + a, v * x + u * y + b)
    return values


def main():
    n, order = 12, 4
    p = [1]
    for k in range(1, n + 1):
        for _ in range(order):
            p = multiply(p, [k * k, 0, 1])

    # Use w = 4(s - 1/2), with witness w = 1 + 17i.
    a, b = jet(p, 1, 17, 1)[0]
    assert (a, b) != (0, 0)
    if b == 0:
        p = [0, 0] + p
        a, b = jet(p, 1, 17, 1)[0]
    assert b != 0
    d = a * a + b * b

    # H = ((P - a)**2 + b**2) / d, built with integer coefficients.
    q = p.copy()
    q[0] -= a
    numerator = multiply(q, q)
    numerator[0] += b * b
    baseline = [d, 0, d]
    alternative = multiply([1, 0, 1], numerator)
    assert all(c == 0 for c in alternative[1::2])

    points = [k for k in range(-n, n + 1) if k]
    matches = 0
    for k in points:
        left = jet(baseline, 0, k, order)
        right = jet(alternative, 0, k, order)
        assert left == right
        matches += sum(x == y for x, y in zip(left, right))
    assert matches == 96

    # P is real on the imaginary axis, so the numerator of H is at least b**2 there.
    assert b * b > 0 and all(c == 0 for c in p[1::2])
    witnesses = [(1, 17), (1, -17), (-1, 17), (-1, -17)]
    for u, v in witnesses:
        assert 0 < 2 + u < 4 and u != 0
        assert jet(alternative, u, v, 1) == [(0, 0)]
        assert jet(baseline, u, v, 1) != [(0, 0)]

    print(f'Exact matches: {matches} Taylor coefficients at {len(points)} points, through derivative order {order - 1}.')
    print('Both polynomials have exactly the same two simple critical-line zeros: s = 1/2 +/- i/4.')
    print('Baseline has no other zeros. Alternative has at least four additional strip zeros: s = 1/4 or 3/4, each with Im(s) = +/- 17/4.')
    print('Both polynomials satisfy reflection about s = 1/2 and conjugation symmetry. No floating-point arithmetic was used.')


if __name__ == '__main__':
    main()
