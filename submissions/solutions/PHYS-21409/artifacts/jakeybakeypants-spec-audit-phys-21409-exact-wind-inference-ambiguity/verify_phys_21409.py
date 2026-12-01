from fractions import Fraction


def wind_signals(mass_loss, filling):
    assert mass_loss > 0 and 0 < filling <= 1
    # Steady constant-speed wind: clump density is clump_norm / r**2.
    # The interclump medium is empty. Common physical constants are normalized out.
    clump_norm = mass_loss / filling
    radial_integral = Fraction(1, 2)  # Integral of r**(-2) from 1 to 2.
    # The r**2 volume weight converts the quadratic emissivity to r**(-2).
    quadratic_luminosity = radial_integral * filling * clump_norm**2
    # A density-linear radial column also integrates r**(-2).
    linear_column = radial_integral * filling * clump_norm
    return quadratic_luminosity, linear_column


def main():
    smooth = (Fraction(10), Fraction(1))
    clumped = (Fraction(1), Fraction(1, 100))
    lum_a, col_a = wind_signals(*smooth)
    lum_b, col_b = wind_signals(*clumped)
    assert lum_a == lum_b == 50
    assert smooth[0] / clumped[0] == col_a / col_b == 10
    print('Exact normalized recombination luminosities:', lum_a, lum_b)
    print('Distinct normalized mass-loss rates:', smooth[0], clumped[0])
    print('Distinguishing density-linear columns:', col_a, col_b)
    print('Mass-loss ratio at exactly equal luminosity:', smooth[0] / clumped[0])
    print('At fixed filling factor f, luminosity 50 gives M**2 = 100*f.')
    print('With f unspecified, every 0 < M <= 10 fits exactly at f = M**2 / 100.')
    print('This demonstrates non-identifiability in the stated model, not acceptance by the pending adapter.')


if __name__ == '__main__':
    main()
