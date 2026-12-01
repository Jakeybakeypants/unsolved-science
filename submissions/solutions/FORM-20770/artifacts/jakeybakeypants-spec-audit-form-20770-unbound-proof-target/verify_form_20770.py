from math import factorial, prod


def multiply_by_linear(coefficients, root):
    result = [0] * (len(coefficients) + 1)
    for i, coefficient in enumerate(coefficients):
        result[i] -= root * coefficient
        result[i + 1] += coefficient
    return result


def value_at(coefficients, x):
    value = 0
    for coefficient in reversed(coefficients):
        value = value * x + coefficient
    return value


def main():
    size = 64
    domain = range(size)
    polynomial = [1]
    for root in domain:
        polynomial = multiply_by_linear(polynomial, root)

    bounded_residuals = [value_at(polynomial, x) for x in domain]
    assert bounded_residuals == [0] * size
    assert len(polynomial) == size + 1 and polynomial[-1] == 1

    witness = size
    residual = value_at(polynomial, witness)
    assert residual == prod(witness - root for root in domain)
    assert residual == factorial(size) and residual != 0

    print('Specification counterexample only; no repository adapter is invoked.')
    print(f'One polynomial: degree {len(polynomial) - 1}, integer coefficients')
    print(f'Bounded target, P(x) = 0 for every x in [0, {size - 1}]: TRUE')
    print(f'Exact checks: {size}/{size} zero residuals')
    print('Universal target, P(x) = 0 for every nonnegative integer x: FALSE')
    print(f'Exact counterexample: x = {witness}, P(x) = {residual} = {size}!')


if __name__ == '__main__':
    main()
