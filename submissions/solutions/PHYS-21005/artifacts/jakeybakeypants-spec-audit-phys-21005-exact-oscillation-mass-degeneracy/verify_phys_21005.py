from collections import defaultdict
from fractions import Fraction as F


def probability_coefficients(u, masses_sq, a, b):
    # Collect coefficients of exp(-i * gap * x), with x proportional to L/E.
    weights = [u[b][i] * u[a][i] for i in range(3)]
    coeff = defaultdict(F)
    for i in range(3):
        for j in range(3):
            gap = masses_sq[i] - masses_sq[j]
            coeff[gap] += weights[i] * weights[j]
    return {gap: value for gap, value in coeff.items() if value}


def beta_mass_sq(u, masses_sq):
    return sum(u[0][i] ** 2 * masses_sq[i] for i in range(3))


def main():
    # Rational orthogonal mixing matrix, chosen for exact arithmetic, not fitted.
    v = (1, 2, 3)
    u = [[F(int(a == i)) - F(v[a] * v[i], 7) for i in range(3)] for a in range(3)]
    for a in range(3):
        for b in range(3):
            assert sum(u[a][i] * u[b][i] for i in range(3)) == int(a == b)

    # Squared masses in units of 10^-6 eV^2. Both spectra are nonnegative.
    first = (0, 74, 2500)
    second = tuple(value + 400 for value in first)
    errors = []
    for a in range(3):
        for b in range(3):
            left = probability_coefficients(u, first, a, b)
            right = probability_coefficients(u, second, a, b)
            assert sum(left.values()) == int(a == b)
            assert any(gap != 0 for gap in left)
            errors.extend(abs(left.get(gap, 0) - right.get(gap, 0)) for gap in left.keys() | right.keys())

    max_error = max(errors)
    beta_first = beta_mass_sq(u, first)
    beta_second = beta_mass_sq(u, second)
    assert len(errors) == 63 and max_error == 0
    assert first[0] == 0 and second[0] == 400
    assert beta_second - beta_first == 400
    print(f'Nine nonconstant vacuum oscillation channels, {len(errors)} exact coefficients compared')
    print(f'Maximum coefficient discrepancy: {max_error}; the full probability functions agree for every L/E')
    print('Lightest neutrino mass: 0 versus 20 meV')
    print(f'Effective beta-decay mass squared: {beta_first} versus {beta_second}, in units of 10^-6 eV^2')
    print(f'Exact beta-decay mass-squared difference: {beta_second - beta_first} in those units')


if __name__ == '__main__':
    main()
