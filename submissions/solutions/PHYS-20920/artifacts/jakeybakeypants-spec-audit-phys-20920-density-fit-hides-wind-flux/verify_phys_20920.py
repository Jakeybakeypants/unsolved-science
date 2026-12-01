from fractions import Fraction as F


def main():
    # Dimensionless steady spherical wind on 1 <= r <= 8, with GM = 1.
    # rho = r**(-2), p = r**(-3)/3, and u is a positive constant.
    # Continuity reduces to r**2*rho*u = u. In the momentum equation,
    # the pressure and gravity accelerations are +r**(-2) and -r**(-2).
    # The closure 9*p**2 = rho**3 is the positive polytrope p = rho**(3/2)/3.
    profiles = []
    for u in (F(1), F(2)):
        density = []
        flux = []
        max_residual = F(0)
        for k in range(1, 65):
            r = F(1) + F(k - 1, 9)
            rho = 1 / r**2
            p = 1 / (3 * r**3)
            drho = -2 / r**3
            dp = -1 / r**4
            continuity = u * (2 * r * rho + r**2 * drho)
            momentum = dp / rho + 1 / r**2
            closure = 9 * p**2 - rho**3
            max_residual = max(max_residual, abs(continuity), abs(momentum), abs(closure))
            density.append(rho)
            flux.append(r**2 * rho * u)
        assert max_residual == 0
        assert all(value == u for value in flux)
        profiles.append((density, flux[0]))
        print(f'Outward speed {u}: maximum exact equation residual = {max_residual}; mass flux per solid angle = {flux[0]}')
    density_error = max(abs(a - b) for a, b in zip(profiles[0][0], profiles[1][0]))
    flux_ratio = profiles[1][1] / profiles[0][1]
    # Exact radial column of the shared density on the stated shell.
    # This column is a simple check, not a model of instrument radiance.
    radial_column = 1 / F(1) - 1 / F(8)
    assert density_error == 0 and flux_ratio == 2
    print(f'Maximum density difference at 64 radii = {density_error}')
    print(f'Exact radial density column for both winds = {radial_column}')
    print(f'Mass flux ratio = {flux_ratio}; doubling the flux leaves the entire density profile unchanged')


if __name__ == '__main__':
    main()
