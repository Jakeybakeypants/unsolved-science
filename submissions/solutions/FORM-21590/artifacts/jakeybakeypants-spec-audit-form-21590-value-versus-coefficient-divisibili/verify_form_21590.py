from math import factorial, gcd


def falling_factorial_coefficients(n):
    coefficients = [1]
    for root in range(n):
        updated = [0] * (len(coefficients) + 1)
        for power, coefficient in enumerate(coefficients):
            updated[power] -= root * coefficient
            updated[power + 1] += coefficient
        coefficients = updated
    return coefficients


def value(coefficients, x):
    result = 0
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


def main():
    n = 18
    modulus = 2 ** 16
    coefficients = falling_factorial_coefficients(n)
    zero_values = sum(value(coefficients, r) % modulus == 0 for r in range(modulus))
    content = gcd(*coefficients)
    leading_remainder = coefficients[-1] % modulus
    assert factorial(n) % modulus == 0
    assert value(coefficients, n) == factorial(n)
    assert zero_values == modulus
    assert content == leading_remainder == 1
    print(f'Degree {n}, modulus {modulus}')
    print(f'Exact integer-value check: PASS ({zero_values}/{modulus} residue classes)')
    print('Every integer lies in a checked class; integer polynomial evaluation preserves congruence.')
    print(f'Exact coefficientwise check: FAIL (coefficient gcd {content}, leading remainder {leading_remainder})')
    print('The same polynomial induces the zero function modulo the modulus but is not the zero polynomial modulo it.')


if __name__ == '__main__':
    main()
