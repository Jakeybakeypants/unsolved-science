from fractions import Fraction
from math import factorial


def vanishing_polynomial(size):
    coeffs = [1]
    for root in range(size):
        product = [0] * (len(coeffs) + 1)
        for i, value in enumerate(coeffs):
            product[i] -= root * value
            product[i + 1] += value
        coeffs = product
    return tuple(Fraction(value, factorial(size)) for value in coeffs)


def value_at(coeffs, x):
    value = Fraction(0)
    for coefficient in reversed(coeffs):
        value = value * x + coefficient
    return value


def verify_finite_goal(coeffs, declared_domain):
    return all(value_at(coeffs, x) == 0 for x in declared_domain)


def verify_rational_identity(coeffs):
    return not any(coeffs)


def main():
    size = 64
    domain = tuple(range(size))
    zero = (Fraction(0),)
    impostor = vanishing_polynomial(size)
    finite_results = tuple(verify_finite_goal(p, domain) for p in (zero, impostor))
    identity_results = tuple(verify_rational_identity(p) for p in (zero, impostor))
    witnesses = tuple(value_at(impostor, x) for x in (size, size + 1))
    assert finite_results == (True, True)
    assert identity_results == (True, False)
    assert witnesses == (1, 65)
    print(f'Exhaustive exact checks on {size} declared inputs: {finite_results}')
    print(f'Exact identity over all rationals, same candidates: {identity_results}')
    print(f'Nonzero candidate: p({size}) = {witnesses[0]}, p({size + 1}) = {witnesses[1]}')
    print('Both finite claims are proved exactly; only one implies the intended zero identity in this example.')


if __name__ == '__main__':
    main()
