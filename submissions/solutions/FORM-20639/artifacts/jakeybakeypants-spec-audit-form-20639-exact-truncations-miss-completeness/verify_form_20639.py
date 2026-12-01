def truncation(n):
    # Bit j is the coefficient of x**j over F_2.
    value = 0
    j = 1
    while j < n:
        value |= 1 << j
        j *= 2
    return value


def coefficient(poly, j):
    return (poly >> j) & 1


def obstruction(d):
    # Bound both numerator and denominator degrees by d.
    h = 1 << d.bit_length()
    k = 2 * h
    target = truncation(k + 1)
    assert k > d
    assert coefficient(target, k) == 1
    # These are all the coefficients multiplying the free denominator bits
    # in the degree-k coefficient of denominator times target.
    free = sum(coefficient(target, k - j) for j in range(1, d + 1))
    assert free == 0
    return k + 1


def main():
    # For any depth n the target is represented exactly by the polynomial
    # truncation(n), an element of F_2[x] localized at (x).
    depths = sorted(set(range(1, 129)) | {256, 1024, 8192, 16385})
    deepest = truncation(depths[-1])
    for n in depths:
        representative = truncation(n)
        assert representative.bit_length() <= n
        assert representative == deepest & ((1 << n) - 1)
    print(f'Exact compatible polynomial lifts: {len(depths)}/{len(depths)} depths; maximum depth {depths[-1]}')

    for d in (0, 1, 7, 31, 127, 1023, 4096):
        n = obstruction(d)
        print(f'Degree bound {d}: at modulus x^{n}, every normalized denominator gives product coefficient 1 at degree {n - 1}; every allowed numerator gives 0')

    print('For arbitrary d, choose h a power of two greater than d. Between h and 2*h all coefficients are zero. At degree 2*h the product coefficient is therefore 1 for every denominator with constant coefficient 1.')
    print('Every finite truncation lifts, but no single element of F_2[x] localized at (x) lifts the compatible family.')


if __name__ == '__main__':
    main()
