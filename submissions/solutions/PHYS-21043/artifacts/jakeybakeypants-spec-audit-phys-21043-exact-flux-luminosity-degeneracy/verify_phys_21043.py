from fractions import Fraction


def scaled_flux(eddington_ratio, distance):
    return eddington_ratio / distance**2


def main():
    # Fix black hole mass and the angular emission factor along the line of sight.
    # For isotropic emission, the scaled flux is 4 pi F d0^2 / L_Edd.
    # Distances are expressed in units of the common reference distance d0.
    low_ratio, low_distance = Fraction(1, 100), Fraction(1)
    high_ratio, high_distance = Fraction(1), Fraction(10)
    target_flux = Fraction(1, 100)
    low_residual = scaled_flux(low_ratio, low_distance) - target_flux
    high_residual = scaled_flux(high_ratio, high_distance) - target_flux

    # Illustrative classification threshold, absent from the catalog entry.
    threshold = Fraction(1, 2)
    assert low_residual == high_residual == 0
    assert low_ratio < threshold <= high_ratio
    assert high_ratio / low_ratio == 100

    print(f'Common scaled bolometric flux: {target_flux}')
    print(f'Exact flux residuals: {low_residual}, {high_residual}')
    print(f'Eddington ratios: {low_ratio}, {high_ratio}')
    print(f'Intrinsic luminosity ratio at fixed mass: {high_ratio / low_ratio}')
    print(f'Opposite classifications at illustrative threshold {threshold}')


if __name__ == '__main__':
    main()
