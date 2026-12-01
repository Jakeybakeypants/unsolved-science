from fractions import Fraction as Q


def main():
    half = Q(1, 2)
    print('Exact comparison in normalized units; z = exp(t).')
    for omega in (Q(1), Q(1, 2), Q(1, 3)):
        z = (1 + 1 / omega**2) / 2
        # Differentiate the shared trajectory omega = (2*z - 1)^(-1/2).
        trajectory = (-z * omega**3, -z * omega**3 + 3 * z**2 * omega**5)
        # Model A: all torque is cubic, with K(t) = exp(t).
        d_a = -z * omega**3
        dd_a = -z * omega**3 - 3 * z * omega**2 * d_a
        # Model B: constant linear and cubic torque coefficients.
        d_b = -half * omega - half * omega**3
        dd_b = -(half + 3 * half * omega**2) * d_b
        assert (d_a, dd_a) == trajectory == (d_b, dd_b)
        n_a = omega * dd_a / d_a**2
        n_b = omega * dd_b / d_b**2
        linear_fraction_a = Q(0)
        linear_fraction_b = half * omega / (-d_b)
        assert n_a == n_b == (1 + 3 * omega**2) / (1 + omega**2)
        assert linear_fraction_b > linear_fraction_a
        if omega == 1:
            assert n_a == 2 and linear_fraction_b == half
        print(f'omega={omega}, z={z}, omega_dot={d_a}, omega_ddot={dd_a}, n={n_a}; linear torque fractions A={linear_fraction_a}, B={linear_fraction_b}')
    print('PASS: exact timing agreement does not identify the torque decomposition.')


if __name__ == '__main__':
    main()
