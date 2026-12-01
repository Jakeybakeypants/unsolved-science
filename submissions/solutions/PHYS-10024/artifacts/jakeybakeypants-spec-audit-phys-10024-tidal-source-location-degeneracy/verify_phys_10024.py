from fractions import Fraction


def even_polynomial_integral(coefficients):
    return sum(Fraction(2 * coefficient, 2 * k + 1)
               for k, coefficient in enumerate(coefficients))


def shell_tide(radius):
    # Units: 4*pi*G = 1. Surface density is (5*R/2)*(1 + 3*u**2).
    # Project onto P2(u) = (3*u**2 - 1)/2. The density has only
    # degrees 0 and 2, so the interior multipole expansion terminates.
    minimum_density = Fraction(5 * radius, 2)
    degree_two = (Fraction(5, 4) * minimum_density
                  * even_polynomial_integral((-1, 0, 9)))
    # Interior potential is constant - tide*(2*z**2 - x**2 - y**2)/2.
    tide = degree_two / (5 * radius)
    return minimum_density, tide


def main():
    survey_radius, source_cutoff = 1, 4
    inside_radius, outside_radius = 2, 8
    assert survey_radius < inside_radius < source_cutoff < outside_radius
    inside_density, inside_tide = shell_tide(inside_radius)
    outside_density, outside_tide = shell_tide(outside_radius)
    assert inside_density > 0 and outside_density > 0
    assert inside_tide == outside_tide == 1
    print(f'Survey radius: {survey_radius}. Source cutoff: {source_cutoff}.')
    print(f'Shell radii: {inside_radius}, {outside_radius}.')
    print(f'Minimum surface densities: {inside_density}, {outside_density}.')
    for fraction in (Fraction(0), Fraction(1, 2), Fraction(1)):
        total_tide = (1 - fraction) * inside_tide + fraction * outside_tide
        gradient = (-total_tide, -total_tide, 2 * total_tide)
        assert gradient == (-1, -1, 2)
        print(f'Outside share: {100 * fraction}%. '
              f'Acceleration-gradient diagonal: {tuple(map(str, gradient))}. '
              f'Field coefficient mismatch: {total_tide - inside_tide}.')


if __name__ == '__main__':
    main()
