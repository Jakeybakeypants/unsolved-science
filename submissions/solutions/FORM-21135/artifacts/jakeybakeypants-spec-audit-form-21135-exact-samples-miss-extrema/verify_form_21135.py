from fractions import Fraction


def polynomial(x):
    return 1 - x * (x - Fraction(1, 2))


def main():
    # Model an exact pointwise check for the illustrative claim |p(x)| <= 1 on [0, 1].
    sample_points = (Fraction(0), Fraction(1, 2), Fraction(1))
    bound = Fraction(1)
    sample_values = tuple(polynomial(x) for x in sample_points)
    sample_max = max(map(abs, sample_values))

    # This concave quadratic has derivative 1/2 - 2*x.
    # Its endpoints and stationary point suffice to compute its uniform norm.
    stationary_point = Fraction(1, 4)
    assert Fraction(1, 2) - 2 * stationary_point == 0
    critical_points = (Fraction(0), stationary_point, Fraction(1))
    uniform_norm = max(abs(polynomial(x)) for x in critical_points)

    assert sample_values == (Fraction(1), Fraction(1), Fraction(1, 2))
    assert sample_max == bound < uniform_norm == Fraction(17, 16)
    print('Exact sample values:', ', '.join(map(str, sample_values)))
    print(f'Exact pointwise check passes: sampled maximum {sample_max} <= {bound}')
    print(f'Uniform bound fails: |p({stationary_point})| = {uniform_norm} > {bound}')
    print(f'Uniform norm exceeds the stated bound by {uniform_norm - bound}')


if __name__ == '__main__':
    main()
