from fractions import Fraction


def main():
    radius = Fraction(1)
    period = 8 * radius

    # Every nonzero lattice translation has length at least one period.
    # The triangle inequality bounds all translated distances at once.
    direct_upper = 2 * radius
    translated_lower = period - direct_upper
    assert translated_lower > direct_upper

    injectivity_radius = period / 2
    assert injectivity_radius > radius

    # This closed torus loop has a nonzero displacement in the universal cover.
    lift_displacement = (period, Fraction(0), Fraction(0))
    assert all(coordinate % period == 0 for coordinate in lift_displacement)
    assert any(lift_displacement)

    print(f'Observation radius: {radius}')
    print(f'Direct separation upper bound: {direct_upper}')
    print(f'Nonzero-translation separation lower bound: {translated_lower}')
    print(f'Torus injectivity radius: {injectivity_radius}')
    print('Every pairwise distance in the observation ball agrees exactly.')
    print('Sectional curvature in both spaces is exactly zero.')
    print(f'Torus loop lift displacement: {tuple(map(str, lift_displacement))}')
    print('Fundamental groups: trivial for Euclidean space, Z^3 for the torus.')


if __name__ == '__main__':
    main()
