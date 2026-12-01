from fractions import Fraction as F
from math import exp, expm1


def creep(j0, dj, t):
    return float(j0) - float(dj) * expm1(-t)


def relaxation(j0, dj, t):
    initial = float(1 / j0)
    plateau = float(1 / (j0 + dj))
    rate = float((j0 + dj) / j0)
    return plateau + (initial - plateau) * exp(-rate * t)


def axial_coefficients(shear, bulk):
    return tuple(g / 3 + k / 9 for g, k in zip(shear, bulk))


def main():
    shear_a = (F(1), F(1, 2))
    shear_b = (F(1), F(1))
    bulk_a = (F(1, 3), F(7, 4))
    bulk_b = (F(1, 3), F(1, 4))
    assert all(x > 0 for pair in (shear_a, shear_b, bulk_a, bulk_b) for x in pair)
    axial_a = axial_coefficients(shear_a, bulk_a)
    axial_b = axial_coefficients(shear_b, bulk_b)
    assert axial_a == axial_b == (F(10, 27), F(13, 36))

    grid = [i / 256 for i in range(4097)]
    creep_error = max(abs(creep(*shear_a, t) / 3 + creep(*bulk_a, t) / 9 - creep(*shear_b, t) / 3 - creep(*bulk_b, t) / 9) for t in grid)
    relaxation_error = max(abs(relaxation(*axial_a, t) - relaxation(*axial_b, t)) for t in grid)
    plateau_a = 1 / sum(shear_a)
    plateau_b = 1 / sum(shear_b)
    relative_gap = (plateau_a - plateau_b) / plateau_a
    shear_gap = abs(relaxation(*shear_a, 8) - relaxation(*shear_b, 8))

    assert creep_error < 1e-14
    assert relaxation_error == 0
    assert relative_gap == F(1, 4) and shear_gap > 0.16
    print(f'Exact shared axial creep coefficients: J0={axial_a[0]}, delta={axial_a[1]}')
    print(f'Max axial creep discrepancy on {len(grid)} samples: {creep_error:.3e}')
    print(f'Max axial stress-relaxation discrepancy: {relaxation_error:.3e}')
    print(f'Shear relaxation plateaus: A={plateau_a}, B={plateau_b}; B is {float(relative_gap):.0%} below A')
    print(f'Shear relaxation gap at t=8: {shear_gap:.6f}, despite equal initial shear moduli')


if __name__ == '__main__':
    main()
