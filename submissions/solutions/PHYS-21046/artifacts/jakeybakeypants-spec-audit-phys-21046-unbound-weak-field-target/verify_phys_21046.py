from fractions import Fraction


def weak_field_coefficients(gamma):
    # Use units with c = 1 and U = GM/r. The static metric has
    # g_tt = -(1 - 2U) and g_ij = (1 + 2 gamma U) delta_ij
    # to first order in U. Slow-body acceleration depends on g_tt.
    slow_body_coefficient = Fraction(1)
    # The null optical index is 1 + (1 + gamma) U to first order.
    # Along the undeflected ray, integrating its transverse gradient
    # gives a deflection magnitude of 2(1 + gamma) GM/b.
    # In z/b coordinates the dimensionless integral has primitive
    # t/sqrt(1 + t*t), with exact limits -1 and 1.
    ray_integral = Fraction(1) - Fraction(-1)
    deflection_coefficient = ray_integral * (1 + gamma)
    return slow_body_coefficient, deflection_coefficient


def main():
    first = weak_field_coefficients(Fraction(0))
    second = weak_field_coefficients(Fraction(1))
    assert first[0] == second[0] == 1
    assert first[1] == 2 and second[1] == 4
    print(f'Newtonian acceleration coefficients in GM/r^2: {first[0]}, {second[0]}')
    print(f'Leading light-deflection coefficients in GM/b: {first[1]}, {second[1]}')
    print(f'Deflection ratio: {second[1] / first[1]}')
    print('Exact agreement on the acceleration coefficient leaves the deflection coefficient unidentified.')


if __name__ == '__main__':
    main()
