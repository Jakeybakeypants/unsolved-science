from itertools import product
from math import factorial
from fractions import Fraction


def main():
    degree, height, n = 4, 3, 16
    fact = factorial(n)
    q = n * fact
    lo = n * sum(fact // factorial(k) for k in range(n + 1))
    # The factorial series and a geometric tail bound put e in (lo/q, (lo+1)/q).
    assert 2 * q < lo < lo + 1 < 3 * q
    surrogate = Fraction(2 * lo + 1, 2 * q)
    a, b = surrogate.numerator, surrogate.denominator
    assert lo * b < a * q < (lo + 1) * b

    # Uniform bound on the absolute derivative of every tested polynomial on [2, 3].
    derivative_bound = height * sum(k * 3 ** (k - 1) for k in range(1, degree + 1))
    margin = derivative_bound * q ** (degree - 1)
    weights = [lo ** k * q ** (degree - k) for k in range(degree + 1)]
    surrogate_weights = [a ** k * b ** (degree - k) for k in range(degree + 1)]
    count = 0
    for coeffs in product(range(-height, height + 1), repeat=degree + 1):
        if not any(coeffs):
            continue
        value = sum(c * w for c, w in zip(coeffs, weights))
        # The derivative bound certifies this sign throughout the enclosure.
        assert abs(value) > margin
        surrogate_value = sum(c * w for c, w in zip(coeffs, surrogate_weights))
        assert surrogate_value != 0 and (surrogate_value > 0) == (value > 0)
        count += 1

    assert count == (2 * height + 1) ** (degree + 1) - 1 == 16806
    assert max(a, b) > height and b * surrogate - a == 0
    print(f'Exact common enclosure width: 1/{q}')
    print(f'Identical certified nonzero signs: {count}/{count} integer polynomials of degree <= {degree} and coefficient height <= {height}')
    print(f'Algebraic surrogate: {a}/{b}; exact annihilator: {b}*X - {a}')
    print('The other input is e, known to be transcendental by Hermite theorem.')


if __name__ == '__main__':
    main()
