from fractions import Fraction


def force_balance(charge, mass, scalar_charge):
    # Normalized long-range force terms for identical particles.
    return charge**2 - mass**2 - scalar_charge**2


def main():
    charge = Fraction(5)
    mass_at_background = Fraction(3)
    # Each slope defines a local mass function m(phi) = 3 + slope * phi.
    # The background is phi = 0 and the scalar kinetic term is canonical.
    slopes = (Fraction(0), Fraction(5))
    charge_mass_margin = charge**2 - mass_at_background**2
    balances = tuple(force_balance(charge, mass_at_background, slope) for slope in slopes)
    assert charge_mass_margin == 16
    assert balances == (16, -9)
    assert tuple(balance >= 0 for balance in balances) == (True, False)
    print(f'Both models: charge={charge}, background mass={mass_at_background}, charge-mass margin={charge_mass_margin}')
    for slope, balance in zip(slopes, balances):
        print(f'Scalar charge={slope}, full force margin={balance}, non-attraction={balance >= 0}')
    print('The same exact charge-mass certificate is compatible with opposite force verdicts.')


if __name__ == '__main__':
    main()
