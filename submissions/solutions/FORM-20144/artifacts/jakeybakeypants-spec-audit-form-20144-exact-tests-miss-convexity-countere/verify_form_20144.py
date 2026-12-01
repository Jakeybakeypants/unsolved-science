from fractions import Fraction


def value(coefficients, x):
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


def integral_mean(coefficients):
    return sum(Fraction(coefficient, degree + 1)
               for degree, coefficient in enumerate(coefficients)
               if degree % 2 == 0)


def samples(coefficients):
    return tuple(value(coefficients, x) for x in (-1, 0, 1))


def three_node_bound(coefficients):
    left, center, right = samples(coefficients)
    return Fraction(left + 4 * center + right, 6)


def main():
    for k in range(65):
        monomial = [0] * (2 * k) + [1]
        assert integral_mean(monomial) <= three_node_bound(monomial)
    print('Exact upper-bound checks passed for all 65 even monomials through degree 128.')

    quadratic = [0, 0, 1]
    quartic = [0, 0, Fraction(6, 5), 0, Fraction(-1, 5)]
    curvature_scale = 2 * quartic[2]
    assert curvature_scale == -12 * quartic[4] > 0
    print(f'Quartic second derivative is {curvature_scale} * (1 - x^2), nonnegative on [-1, 1].')

    assert samples(quadratic) == samples(quartic) == (1, 0, 1)
    bound = three_node_bound(quartic)
    mean = integral_mean(quartic)
    assert integral_mean(quadratic) == bound == Fraction(1, 3)
    assert mean == Fraction(9, 25)
    assert mean - bound == Fraction(2, 75)
    print('Both functions have endpoint and midpoint values (1, 0, 1).')
    print(f'Shared upper bound: {bound}; quadratic mean: {integral_mean(quadratic)}.')
    print(f'Quartic mean: {mean}; exact violation: {mean - bound} (8 percent above the bound).')


if __name__ == '__main__':
    main()
