from fractions import Fraction as F


def model(radiation):
    matter = (5 - 15 * radiation) / 7
    vacuum = 1 - matter - radiation
    assert min(vacuum, matter, radiation) >= 0
    return vacuum, matter, radiation


def expansion_squared(densities, z):
    vacuum, matter, radiation = densities
    x = 1 + z
    return vacuum + matter * x**3 + radiation * x**4


def present_deceleration(densities):
    _, matter, radiation = densities
    # For E = H/H0, q(0) = -1 + (d E^2 / dz)(0) / (2 E^2(0)).
    return -1 + (3 * matter + 4 * radiation) / (2 * expansion_squared(densities, 0))


def main():
    a = model(F(1, 30))
    b = model(F(1, 5))
    for z, expected in ((0, 1), (1, 6)):
        assert expansion_squared(a, z) == expansion_squared(b, z) == expected
        print(f'Exact common value at z={z}: E^2={expected}')
    qa, qb = present_deceleration(a), present_deceleration(b)
    assert qa == F(13, 420) and qb == -F(6, 35)
    print(f'Model A: densities={a}, q(0)={qa} (decelerating)')
    print(f'Model B: densities={b}, q(0)={qb} (accelerating)')
    difference = expansion_squared(b, 2) - expansion_squared(a, 2)
    assert difference == F(85, 21)
    print(f'At z=2, E_B^2 - E_A^2 = {difference}')
    low = present_deceleration(model(F(1, 3)))
    high = present_deceleration(model(F(0)))
    assert (low, high) == (-F(1, 3), F(1, 14))
    # The density fractions and q(0) vary affinely with radiation.
    print(f'Exact q(0) range at the same two expansion values: [{low}, {high}]')
    print('This is a specification witness, not a test of a deployed verifier.')


if __name__ == '__main__':
    main()
