from fractions import Fraction


def main():
    # Compression is positive. The principal stresses and all tractions are in MPa.
    vertical = Fraction(100)
    horizontal = Fraction(40)
    dip_tangent = Fraction(5, 12)
    denominator = 1 + dip_tangent**2
    normal = (vertical + horizontal * dip_tangent**2) / denominator
    shear = (vertical - horizontal) * dip_tangent / denominator

    # Cohesionless Coulomb onset with unit effective-stress coefficient.
    friction_values = (Fraction(1, 4), Fraction(3, 8))
    pressures = tuple(normal - shear / friction for friction in friction_values)
    test_pressure = Fraction(20)
    assert 0 < test_pressure < horizontal
    print(f'Dip tangent={dip_tangent}, normal traction={normal} MPa, shear traction={shear} MPa')
    margins = []
    for friction, pressure in zip(friction_values, pressures):
        assert 0 < pressure < horizontal
        assert normal - pressure > 0
        residual = shear - friction * (normal - pressure)
        assert residual == 0
        margin = shear - friction * (normal - test_pressure)
        margins.append(margin)
        print(f'Friction={friction}, fitted pore pressure={pressure} MPa, exact onset residual={residual} MPa')
        print(f'At pore pressure={test_pressure} MPa, shear excess={margin} MPa')

    assert pressures[0] < test_pressure < pressures[1]
    assert margins[0] > 0 > margins[1]
    print(f'Fitted pore pressures differ by {pressures[1] - pressures[0]} MPa')
    print('Both parameter sets fit the same exact onset and predict opposite sides of the slip threshold at the same independently specified pressure.')


if __name__ == '__main__':
    main()
