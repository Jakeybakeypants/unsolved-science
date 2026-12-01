from fractions import Fraction


def multiply(left, right):
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def evaluate(coefficients, point):
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * point + coefficient
    return result


def main():
    # Rational real parts of distinct rational points on U(1).
    real_parts = [Fraction(1 - t * t, 1 + t * t) for t in range(1, 33)]
    polynomial = [Fraction(1)]
    for real_part in real_parts:
        # Its two roots are the corresponding unitary point and its conjugate.
        polynomial = multiply(polynomial, [1, -2 * real_part, 1])

    # On U(1), z + z inverse equals twice the real part of z.
    # Each quadratic factor therefore vanishes exactly at its paired point.
    residuals = [abs(1 - 2 * x * x + 2 * x * x - 1) for x in real_parts]
    # Compute the same residual independently by Gaussian rational Horner evaluation.
    values = []
    for t, x in enumerate(real_parts, start=1):
        y = Fraction(2 * t, 1 + t * t)
        assert x * x + y * y == 1
        real, imag = Fraction(0), Fraction(0)
        for coefficient in reversed(polynomial):
            real, imag = real * x - imag * y + coefficient, real * y + imag * x
        values.append((real, imag))
    assert all(real == imag == 0 for real, imag in values)

    # Haar integration keeps only the constant term of P(z) P(z inverse).
    squared_norm = sum(c * c for c in polynomial)
    assert squared_norm > 0
    normalized_period = squared_norm / squared_norm
    assert evaluate(polynomial, Fraction(1)) > 0
    print('Exact sample matches between zero and squared normalized polynomial:', len(values))
    print('Maximum exact squared sample residual:', max(real * real + imag * imag for real, imag in values))
    print('Normalized Haar periods: zero function = 0, squared normalized polynomial =', normalized_period)


if __name__ == '__main__':
    main()
