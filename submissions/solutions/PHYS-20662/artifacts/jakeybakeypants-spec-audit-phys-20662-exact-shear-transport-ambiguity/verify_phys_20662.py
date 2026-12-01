from fractions import Fraction as F


def main():
    # Inviscid, steady, rigid-lid Boussinesq channel on an f-plane.
    # The channel is periodic along x, with impermeable sidewalls and bottom.
    # z ranges from -depth to 0. The flow is (u(z), 0, 0).
    width, depth = 100_000, 1_000
    f, shear, n2 = F(1, 10_000), F(1, 10_000), F(1, 100_000)
    assert n2 > 0

    def candidate(mean_u):
        u0 = mean_u + shear * depth / 2
        # Coefficients of y, y*z, z*z in kinematic pressure.
        py, pyz, pzz = -f * u0, -f * shear, n2 / 2
        # Coefficient residuals for p_y + f*u = 0 and p_z - b = 0.
        # b(y,z) = -f*shear*y + n2*z. Zero coefficients prove
        # equality throughout the domain, not just at sample points.
        residuals = (py + f * u0, pyz + f * shear, pyz + f * shear, 2 * pzz - n2)
        # Compare the full buoyancy and vertical-shear fields.
        diagnostics = (pyz, 2 * pzz, shear)
        transport = width * (u0 * depth - shear * depth**2 / 2)
        return residuals, diagnostics, transport

    r1, d1, q1 = candidate(F(-1, 5))
    r2, d2, q2 = candidate(F(1, 5))
    assert r1 == r2 == (0, 0, 0, 0)
    assert d1 == d2 == (F(-1, 100_000_000), n2, shear)
    assert (q1, q2) == (-20_000_000, 20_000_000)
    print('Both candidates: exact geostrophic and hydrostatic coefficient residuals are zero')
    print(f'Full buoyancy and vertical-shear fields agree: b_y={d1[0]}, b_z={d1[1]}, u_z={d1[2]}')
    print(f'Along-channel transports: {q1 / 1_000_000} and +{q2 / 1_000_000} Sv')
    print(f'Exact transport ambiguity: {(q2 - q1) / 1_000_000} Sv, with opposite signs')


if __name__ == '__main__':
    main()
