from fractions import Fraction


def derivative(coefficients):
    return tuple(power * value for power, value in enumerate(coefficients) if power)


def value_at(coefficients, depth):
    return sum(value * depth ** power for power, value in enumerate(coefficients))


def depth_integral(coefficients):
    return sum(Fraction(2 * value, power + 1)
               for power, value in enumerate(coefficients) if power % 2 == 0)


def kinetic_energy(coefficients):
    return sum(Fraction(left * right, i + j + 1)
               for i, left in enumerate(coefficients)
               for j, right in enumerate(coefficients) if (i + j) % 2 == 0)


def advection(advecting_field, field):
    # Every component depends only on z. The advecting field has constant vertical velocity.
    vertical = advecting_field[2]
    assert len(vertical) == 1
    return tuple(tuple(vertical[0] * coefficient for coefficient in derivative(component))
                 for component in field)


def check_equilibrium(profile):
    velocity = (profile, (0,), (0,))
    magnetic = ((1,), (0,), (0,))
    # Uniform total pressure and unit density in steady, incompressible ideal MHD.
    for field in (velocity, magnetic):
        assert not any(derivative(field[2]))
    for left, right in ((velocity, velocity), (magnetic, magnetic),
                        (velocity, magnetic), (magnetic, velocity)):
        assert all(not any(component) for component in advection(left, right))
    return tuple(value_at(profile, z) for z in (-1, 1))


profiles = [tuple(Fraction(value, 8) for value in coefficients)
            for coefficients in ((0, 5, 0, 10, 0, -7), (0, 11, 0, -10, 0, 7))]
boundaries = [check_equilibrium(profile) for profile in profiles]
momenta = [depth_integral(profile) for profile in profiles]
energies = [kinetic_energy(profile) for profile in profiles]
wall_shears = [value_at(derivative(profile), 1) for profile in profiles]
core_fractions = [(value_at(profile, Fraction(1, 2)) - value_at(profile, Fraction(-1, 2))) / 2
                  for profile in profiles]
assert boundaries == [(-1, 1), (-1, 1)]
assert momenta == [0, 0]
assert energies[0] == energies[1] > 0
assert wall_shears == [0, 2]
assert core_fractions == [Fraction(113, 256), Fraction(143, 256)]
print('Both profiles have zero exact ideal MHD residuals and the same uniform magnetic field.')
print(f'Common wall velocities: {boundaries[0][0]}, {boundaries[0][1]}')
print(f'Common integrated horizontal momentum: {momenta[0]}')
print(f'Common kinetic energy per unit horizontal area: {energies[0]}')
print(f'Upper-wall shear: {wall_shears[0]} versus {wall_shears[1]}')
print(f'Fraction of the velocity jump across the central half: {core_fractions[0]} versus {core_fractions[1]}')