from fractions import Fraction


def channel_flux(profile):
    return sum(Fraction(2 * coefficient, degree + 1)
               for degree, coefficient in enumerate(profile) if degree % 2 == 0)


def value_at(coefficients, y):
    return sum(coefficient * y ** degree
               for degree, coefficient in enumerate(coefficients))


def momentum_residual(profile, body_force):
    # For steady unidirectional flow at unit viscosity and constant
    # pressure, the streamwise momentum equation is u'' + f = 0.
    return tuple(force + (degree + 2) * (degree + 1) * profile[degree + 2]
                 for degree, force in enumerate(body_force))


def main():
    reference = (1, 0, -1, 0)
    candidate = (1, Fraction(1, 4), -1, Fraction(-1, 4))
    constant_force = (2, 0)
    variable_force = (2, Fraction(3, 2))

    for profile in (reference, candidate):
        assert value_at(profile, -1) == value_at(profile, 1) == 0
        assert channel_flux(profile) == Fraction(4, 3)

    assert momentum_residual(reference, constant_force) == (0, 0)
    assert momentum_residual(candidate, variable_force) == (0, 0)
    residual = momentum_residual(candidate, constant_force)
    assert residual == (0, Fraction(-3, 2))
    interior_residual = value_at(residual, Fraction(1, 2))
    assert interior_residual == Fraction(-3, 4)

    print(f'Both profiles have zero wall velocity and exact flux {channel_flux(candidate)}.')
    print('Reference residual under constant forcing: identically zero.')
    print('Candidate residual under variable forcing: identically zero.')
    print(f'Candidate residual under constant forcing at y = 1/2: {interior_residual}.')
    print('Exact flux agreement and an exact solution with different forcing leave the fixed-force momentum equation unsatisfied.')


if __name__ == '__main__':
    main()
