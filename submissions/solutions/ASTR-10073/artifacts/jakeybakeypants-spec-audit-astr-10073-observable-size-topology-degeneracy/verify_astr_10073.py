# Intended repository path: submissions/solutions/ASTR-10073/artifacts/jakeybakeypants-spec-audit-observable-size-topology-degeneracy/verify_astr_10073.py
from fractions import Fraction


def main():
    # Set c = 1, with time in Gyr and length in billion light-years.
    # For flat dust FLRW, a(t) = (t / t0)**(2/3). Substituting
    # t = t0*u**3 gives dt/a(t) = 3*t0 du on 0 < u <= 1.
    present_age = Fraction(31, 2)
    horizon_radius = 3 * present_age
    observable_diameter = 2 * horizon_radius
    assert observable_diameter == 93
    print(f'Shared observable diameter: {observable_diameter} billion light-years')
    print('Euclidean whole-space diameter: infinity')

    squared_diameters = []
    for side in (200, 400):
        # Within the horizon ball, every coordinate separation is at most
        # 2*R. If L/2 > 2*R, no periodic image shortens a pairwise distance.
        half_side = Fraction(side, 2)
        margin = half_side - observable_diameter
        assert margin > 0
        # The maximum shortest periodic displacement has length L/2 per axis.
        diameter_squared = 3 * half_side**2
        squared_diameters.append(diameter_squared)
        print(f'Cubic torus with L={side}: no-wrap margin = {margin} billion light-years, '
              f'whole-space diameter = {half_side}*sqrt(3) billion light-years, '
              f'squared diameter = {diameter_squared} (billion light-years)^2')

    assert squared_diameters == [30000, 120000]
    print('One observable diameter is compatible with two distinct finite whole-space diameters and an infinite one.')


if __name__ == '__main__':
    main()
