from fractions import Fraction as F


def coefficients(mass, stretch, occupancy):
    # Pull the momentum integral back to x in [1, 2] by q = stretch*x.
    # E squared has coefficients for x squared and a squared, respectively.
    energy_sq = (stretch**2, mass**2)
    # Strip common a factors and x powers from the stress kernels.
    # The reduced density kernel squared is rho_factor**2 times E squared.
    rho_factor = occupancy * stretch**3
    rho_sq = tuple(rho_factor**2 * c for c in energy_sq)
    # The reduced pressure kernel squared is p_num divided by p_den.
    p_num = (occupancy * stretch**5 / 3)**2
    p_den = energy_sq
    # Same phase-space normalization for both models.
    number = rho_factor * F(7, 3)
    return rho_sq, p_num, p_den, number


def main():
    m1, m2 = F(3), F(6)
    rho1, pn1, pd1, n1 = coefficients(m1, F(1), F(1, 2))
    rho2, pn2, pd2, n2 = coefficients(m2, F(2), F(1, 32))
    rho_diff = tuple(u - v for u, v in zip(rho1, rho2))
    p_cross_diff = tuple(pn1 * v - pn2 * u for u, v in zip(pd1, pd2))
    assert rho_diff == p_cross_diff == (0, 0)
    assert m2 / m1 == 2 and n2 / n1 == F(1, 2)
    print('Squared density kernel coefficient differences:', *(str(v) for v in rho_diff))
    print('Squared pressure kernel cross-product coefficient differences:', *(str(v) for v in p_cross_diff))
    print('Nonnegative kernels coincide on the same interval for every a > 0.')
    print(f'Masses: {m1} vs {m2}; normalized comoving counts: {n1} vs {n2}.')
    print('Identical relic density, pressure and expanding Friedmann history with all other components fixed.')


if __name__ == '__main__':
    main()
