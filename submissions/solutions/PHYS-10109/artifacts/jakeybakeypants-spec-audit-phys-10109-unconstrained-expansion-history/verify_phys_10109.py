from fractions import Fraction


def age_bounds(omega_lambda: Fraction, terms: int = 64) -> tuple[Fraction, Fraction]:
    """Bound the age in Gyr for a flat dust-plus-Lambda model with Hubble time 15 Gyr."""
    # Substituting u = a**(3/2) in the Friedmann age integral gives
    # 10 * integral_0^1 (1 - omega_lambda * (1 - u**2))**(-1/2) du.
    # The binomial coefficient times the integral of (1 - u**2)**k
    # is 1/(2*k + 1). Bound the positive remainder by a geometric series.
    lower = 10 * sum(omega_lambda**k / (2*k + 1) for k in range(terms))
    tail = 10 * omega_lambda**terms / ((2*terms + 1) * (1 - omega_lambda))
    return lower, lower + tail


def main() -> None:
    star_age = Fraction(14)
    formation_time = Fraction(1, 4)
    required_age = star_age + formation_time
    dust_lower, dust_upper = age_bounds(Fraction(0))
    assert dust_lower == dust_upper == 10
    assert star_age - dust_lower == 4
    print(f'Fixed Hubble time: 15 Gyr. Dust baseline: {dust_lower} Gyr.')
    print(f'Stellar age: {star_age} Gyr. Baseline deficit: {star_age - dust_lower} Gyr.')
    print(f'Minimum cosmic age including formation time: {required_age} Gyr.')

    for omega_lambda in (Fraction(2, 5), Fraction(7, 10)):
        deceleration = (1 - 3 * omega_lambda) / 2
        lower, upper = age_bounds(omega_lambda)
        assert deceleration < 0
        assert upper - lower < Fraction(1, 10**9)
        if omega_lambda == Fraction(2, 5):
            assert upper < star_age
            outcome = 'universe younger than the star'
        else:
            assert lower > required_age
            outcome = 'universe old enough to include stellar formation time'
        print(f'Omega_Lambda={omega_lambda}, q0={deceleration}, age approximately {float(lower):.6f} Gyr: {outcome}.')

    print('Exact rational bounds certify opposite outcomes for two presently accelerating models.')


if __name__ == '__main__':
    main()
