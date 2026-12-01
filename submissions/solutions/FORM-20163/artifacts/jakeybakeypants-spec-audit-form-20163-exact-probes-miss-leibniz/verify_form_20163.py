from itertools import product


def add(left, right):
    result = [0] * max(len(left), len(right))
    for i, coefficient in enumerate(left):
        result[i] += coefficient
    for i, coefficient in enumerate(right):
        result[i] += coefficient
    return tuple(result)


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return tuple(result)


def derivative(polynomial):
    return tuple(i * coefficient for i, coefficient in enumerate(polynomial) if i) or (0,)


def candidate(polynomial, hidden_degree):
    hidden_coefficient = polynomial[hidden_degree] if len(polynomial) > hidden_degree else 0
    return add(derivative(polynomial), (hidden_coefficient,))


def leibniz_residual(left, right, hidden_degree):
    lhs = candidate(multiply(left, right), hidden_degree)
    rhs = add(multiply(candidate(left, hidden_degree), right), multiply(left, candidate(right, hidden_degree)))
    return add(lhs, tuple(-coefficient for coefficient in rhs))


def main():
    probes = list(product(range(-2, 3), repeat=3))
    hidden_degree = 2 * (len(probes[0]) - 1) + 1
    tested = 0
    mismatches = 0
    for left, right in product(probes, repeat=2):
        tested += 1
        mismatches += int(any(leibniz_residual(left, right, hidden_degree)))
    x = (0, 1)
    x_to_fourth = (0,) * (hidden_degree - 1) + (1,)
    witness = leibniz_residual(x, x_to_fourth, hidden_degree)
    assert tested == 15625
    assert mismatches == 0
    assert witness[0] == 1 and not any(witness[1:])
    print(f'Exact integer Leibniz checks passed: {tested - mismatches}/{tested}')
    print(f'Hidden coefficient degree: {hidden_degree}')
    print('Exact Leibniz residual at (x, x^4): 1')


if __name__ == '__main__':
    main()
