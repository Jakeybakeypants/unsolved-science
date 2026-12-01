from fractions import Fraction as Q


def dispersion(k):
    # Cold symmetric electron beams, speeds +1 and -1, total plasma
    # frequency 1, fixed neutralizing ions. Set x = omega squared.
    # The electrostatic dispersion polynomial is x*x - s*x + p.
    a = k * k
    s = 2 * a + 1
    p = a * (a - 1)
    d = s * s - 4 * p
    assert d == 1 + 8 * a and d > 0 and s > 0
    # Clearing denominators adds no roots at the beam resonance.
    assert a * a - s * a + p == -2 * a != 0
    # Real x roots with positive sum: a negative product means
    # exactly one negative x root and hence a growing omega mode.
    return s, p, d, p < 0


def mode_certificate(fundamental, harmonic):
    k = fundamental * harmonic
    return (k, *dispersion(k))


def main():
    short_box = Q(2)
    long_box = Q(1, 2)
    short_checked = mode_certificate(short_box, 1)
    long_checked = mode_certificate(long_box, 4)
    assert short_checked == long_checked == (Q(2), Q(9), Q(12), Q(33), False)
    long_fundamental = mode_certificate(long_box, 1)
    assert long_fundamental == (Q(1, 2), Q(3, 2), Q(-3, 16), Q(3), True)
    # Universal bound, not a finite scan: for every nonzero integer n,
    # (n * short_box) squared is at least short_box squared.
    short_k_squared_lower_bound = short_box * short_box
    assert short_k_squared_lower_bound == 4 > 1
    print('Shared exact certificate: k=2, root sum=9, product=12, discriminant=33; no growing mode')
    print('Short box: all nonzero harmonics have k squared >= 4, so every root product is positive')
    print('Long box: omitted fundamental k=1/2 has root product=-3/16 and discriminant=3; it grows')
    print('The identical exact single-mode certificate is compatible with opposite all-mode verdicts')


if __name__ == '__main__':
    main()
