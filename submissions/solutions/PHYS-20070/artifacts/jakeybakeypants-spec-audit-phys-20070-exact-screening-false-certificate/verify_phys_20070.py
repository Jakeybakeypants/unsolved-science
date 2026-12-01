from fractions import Fraction as Q


def charge(base, a, b):
    # base = exp(phi). Charges and reference densities are normalized.
    return base ** (-a) - base ** b


def equilibrium_certificate(a, b):
    return charge(Q(1), a, b), -(a + b)


def main():
    first = (1, 3)
    second = (2, 2)
    certificate_a = equilibrium_certificate(*first)
    certificate_b = equilibrium_certificate(*second)
    assert certificate_a == certificate_b == (0, -4)
    curvature_a = first[0] ** 2 - first[1] ** 2
    curvature_b = second[0] ** 2 - second[1] ** 2
    assert (curvature_a, curvature_b) == (-8, 0)
    charge_a = charge(Q(2), *first)
    charge_b = charge(Q(2), *second)
    residual = charge_a - charge_b
    assert (charge_a, charge_b, residual) == (Q(-15, 2), Q(-15, 4), Q(-15, 4))
    print('Both exact certificates: equilibrium charge = 0, charge slope = -4')
    print('Second charge derivatives at equilibrium:', curvature_a, curvature_b)
    print('Charges at phi = log(2):', charge_a, charge_b)
    print('Absolute Poisson residual from substituting one charge law for the other:', abs(residual))
    print('Constant phi = 0 satisfies Poisson exactly for both laws, with wave amplitude 0.')


if __name__ == '__main__':
    main()
