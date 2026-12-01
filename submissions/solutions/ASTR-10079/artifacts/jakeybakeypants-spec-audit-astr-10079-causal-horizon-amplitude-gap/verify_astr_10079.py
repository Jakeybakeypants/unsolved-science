from fractions import Fraction as Q


def sky_average_even_polynomial(coefficients):
    return sum((coefficient / (2 * k + 1) for k, coefficient in enumerate(coefficients)), Q(0))


def sky_statistics(epsilon, redshift_factor):
    # The emission brightness is 1 + epsilon * P2(mu).
    constant = redshift_factor * (1 - epsilon / 2)
    quadratic = redshift_factor * 3 * epsilon / 2
    mean = sky_average_even_polynomial((constant, quadratic))
    mean_square = sky_average_even_polynomial((constant**2, 2 * constant * quadratic, quadratic**2))
    return mean, mean_square / mean**2 - 1


def main():
    # Spatially flat radiation-era FLRW with a(eta) = eta and c = 1.
    # A spatially uniform test photon field streams freely after emission.
    eta_emission, eta_observer = Q(1), Q(3)
    antipodal_separation = 2 * (eta_observer - eta_emission)
    combined_particle_horizon_radius = 2 * eta_emission
    assert antipodal_separation > combined_particle_horizon_radius

    # Bolometric brightness scales as the fourth power of the redshift factor.
    brightness_factor = (eta_emission / eta_observer)**4
    isotropic_mean, isotropic_variance = sky_statistics(Q(0), brightness_factor)
    quadrupole_mean, quadrupole_variance = sky_statistics(Q(1, 10), brightness_factor)
    assert isotropic_mean == quadrupole_mean == Q(1, 81)
    assert isotropic_variance == 0
    assert quadrupole_variance == Q(1, 500)

    print(f'Antipodal emission-site separation: {antipodal_separation}')
    print(f'Sum of particle horizon radii at emission: {combined_particle_horizon_radius}')
    print(f'Observed mean bolometric brightness in both models: {isotropic_mean}')
    print(f'Observed fractional sky variance with isotropic initial data: {isotropic_variance}')
    print(f'Observed fractional sky variance with quadrupolar initial data: {quadrupole_variance}')


if __name__ == '__main__':
    main()
