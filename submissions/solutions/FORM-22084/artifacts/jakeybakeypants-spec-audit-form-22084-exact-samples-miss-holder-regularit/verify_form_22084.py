from fractions import Fraction


def triangular_coordinate(y, left, width):
    position = (y - left) / width
    return max(Fraction(0), 1 - abs(2 * position - 1))


def kinetic_energy(width, exponent):
    # A unit-height triangular coordinate raised to exponent has squared integral width / (1 + 2 * exponent).
    return width / (2 * (1 + 2 * exponent))


def main():
    grid_cells = 64
    left = Fraction(1, grid_cells)
    tent_width = Fraction(1, grid_cells)
    cusp_width = tent_width / 2
    tent_exponent = Fraction(1)
    cusp_exponent = Fraction(1, 4)

    # Each velocity on the unit three-torus is (profile(y), 0, 0), with zero pressure.
    # Both are stationary weak Euler solutions: the sole nonzero flux entry is differentiated in x.
    for i in range(grid_cells + 1):
        y = Fraction(i, grid_cells)
        # Both positive powers of zero are exactly zero.
        assert triangular_coordinate(y, left, tent_width) == 0
        assert triangular_coordinate(y, left, cusp_width) == 0

    tent_energy = kinetic_energy(tent_width, tent_exponent)
    cusp_energy = kinetic_energy(cusp_width, cusp_exponent)
    assert tent_energy == cusp_energy == Fraction(1, 384)
    print(f'Matching exact velocity values on all {grid_cells + 1} sampled y planes, at every time')
    print(f'Matching exact kinetic energy at every time: {cusp_energy}')

    # At h = (cusp_width / 2) * 2^(-12*k), the cusp height is 2^(-3*k).
    # Here cusp_width / 2 = 2^(-8), so h^(1/3) is at most 2^(-4*k).
    # The spatial Holder quotient at exponent 1/3 is therefore at least 2^k.
    assert cusp_width / 2 == Fraction(1, 2**8)
    for k in (1, 4, 8, 12):
        h = cusp_width / (2 * 2**(12 * k))
        height = Fraction(1, 2**(3 * k))
        denominator_bound = Fraction(1, 2**(4 * k))
        assert height**4 == triangular_coordinate(left + h, left, cusp_width)
        assert h <= denominator_bound**3
        lower_bound = height / denominator_bound
        assert lower_bound == 2**k
        print(f'Cusp Holder quotient at exponent 1/3 is at least {lower_bound} for k={k}')

    # The same lower bound holds for every positive integer k, so the quotient is unbounded.
    print(f'Tent global Lipschitz constant: {2 / tent_width}')
    print('Times with spatial C^(1/3) regularity on [0, 1]: tent measure 1, cusp measure 0')


if __name__ == '__main__':
    main()
