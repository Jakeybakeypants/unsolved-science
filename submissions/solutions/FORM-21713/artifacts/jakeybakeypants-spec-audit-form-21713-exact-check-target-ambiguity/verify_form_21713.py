from math import factorial


def multiply_by_linear(coeffs, root):
    result = [0] * (len(coeffs) + 1)
    for i, coefficient in enumerate(coeffs):
        result[i] -= root * coefficient
        result[i + 1] += coefficient
    return result


def value_at(coeffs, x):
    value = 0
    for coefficient in reversed(coeffs):
        value = value * x + coefficient
    return value


def main():
    n = 32
    difference = [1]
    for root in range(n):
        difference = multiply_by_linear(difference, root)

    matches = sum(value_at(difference, x) == 0 for x in range(n))
    witness = value_at(difference, n)
    finite_target_accepts = matches == n
    identity_target_accepts = all(coefficient == 0 for coefficient in difference)
    assert finite_target_accepts and not identity_target_accepts
    assert len(difference) - 1 == n and difference[-1] == 1
    assert witness == factorial(n)

    print('Specification demonstration; no deployed verifier is exercised.')
    print(f'Same degree-{n} candidate, compared with the zero polynomial:')
    print(f'  Equality on integers 0 through {n - 1}: {matches}/{n} exact matches; ACCEPT')
    print(f'  Equality on all nonnegative integers: REJECT; P({n}) = {witness}')
    print('Both verdicts use exact integer arithmetic. Only the target changed.')


if __name__ == '__main__':
    main()
