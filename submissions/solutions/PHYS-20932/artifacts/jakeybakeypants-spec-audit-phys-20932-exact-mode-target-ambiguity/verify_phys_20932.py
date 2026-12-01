from fractions import Fraction as F


def radial_residual(gamma, q, omega_sq, a):
    # With G = R = 1, p/rho = q*(1-r*r) and eta = 1 + a*r*r.
    # eta is relative radial displacement. Return the constant and r^2
    # coefficients of the pulsation equation divided by rho*r^4.
    shift = omega_sq - 2*q*(3*gamma - 4)
    return (10*gamma*q*a + shift, -14*gamma*q*a + shift*a)


def verify_star(mass, gamma):
    # In a uniform sphere m(r) = mass*r^3. Hydrostatic balance
    # requires (p/rho)' = -mass*r and p(1) = 0.
    q = mass/2
    assert -2*q == -mass and q - q == 0
    fundamental = 2*q*(3*gamma - 4)
    overtone = fundamental + 14*gamma*q
    for omega_sq, a in ((fundamental, F(0)), (overtone, F(-7, 5))):
        assert omega_sq > 0
        assert radial_residual(gamma, q, omega_sq, a) == (0, 0)
        # The mode is regular at the center. At the surface, the
        # Lagrangian pressure perturbation divided by rho is zero.
        assert -gamma*(q - q)*(3 + 5*a) == 0
    # The constant mode has no node; the second mode has one interior node.
    assert 0 < F(5, 7) < 1
    return fundamental, overtone


m_a, m_b = F(1), F(2)
a = verify_star(m_a, F(5, 3))
b = verify_star(m_b, F(3, 2))
assert a == (F(1), F(38, 3))
assert b == (F(1), F(22))
assert a[0] == b[0] and a[1] != b[1]
print('Exact fundamental squared frequencies:', a[0], b[0])
print('Mean density ratio B/A at fixed radius:', m_b/m_a)
print('Exact first-overtone squared frequencies:', a[1], b[1])
print('Overtone squared-frequency ratio B/A:', b[1]/a[1])
print('The exact fundamental match does not identify the stellar model or its radial spectrum.')
