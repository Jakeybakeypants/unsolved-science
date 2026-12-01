from fractions import Fraction
from math import isqrt, prod


def main():
    digits = [3] * 899 + [1] * 101
    n = len(digits)
    product = prod(digits)
    assert 2684 ** n < product * 1000 ** n < 2686 ** n

    # Consecutive convergents of [0; a_1, ..., a_n].
    p_prev, p = 1, 0
    q_prev, q = 0, 1
    for digit in digits:
        p_prev, p = p, digit * p + p_prev
        q_prev, q = q, digit * q + q_prev
    assert abs(p * q_prev - p_prev * q) == 1
    left, right = sorted((Fraction(p, q), Fraction(p + p_prev, q + q_prev)))
    width = right - left
    assert width == Fraction(1, q * (q + q_prev))
    bits = width.denominator.bit_length() - 1
    assert width <= Fraction(1, 2 ** bits)

    # The complete quotient t for a constant tail b solves t = b + 1/t.
    # Its positive root lies in (b, b+1) and is irrational.
    limits = (1, 4)
    for b in limits:
        discriminant = b * b + 4
        assert isqrt(discriminant) ** 2 != discriminant
        assert b * b - b * b - 1 < 0 < (b + 1) ** 2 - b * (b + 1) - 1
        # The transformed root (p*t+p_prev)/(q*t+q_prev) has the shared prefix.
        # After m tail terms the product is product * b**m, giving limit b.

    m = 100 * n
    # Compare exact geometric means after m tail digits with rational bounds.
    assert product * 50 ** (n + m) < 51 ** (n + m)
    assert product * 4 ** m > 3 ** (n + m)

    # The digit-2 factor in Khinchin's product is 2**log2(9/8).
    # All factors are at least 1, so these comparisons imply K > 17/16.
    assert 9 ** 8 > 2 * 8 ** 8
    assert 17 ** 8 < 2 * 16 ** 8

    print(f'Exactly matched digits: {n}')
    print('Shared prefix geometric mean: 2.684 < G < 2.686 (exact bounds)')
    print(f'Width of the shared continued-fraction interval: at most 2^(-{bits})')
    print(f'After {n + m} digits: G < 1.02 for the first extension, G > 3 for the second')
    print(f'Exact limits of the two extensions: {limits[0]} and {limits[1]}')
    print('The first extension fails the Khinchin limit: K > 17/16 > 1')


if __name__ == '__main__':
    main()
