from fractions import Fraction
from math import log, prod


def main():
    # A mode with factor x has relaxation modulus w times x raised to t.
    factors = [Fraction(k, 5) for k in range(1, 5)]
    factors.append(Fraction(999999, 1000000))

    # The signed weights are the leading coefficients of the Lagrange
    # basis polynomials. Their weighted sum against any polynomial of
    # degree at most three vanishes by polynomial interpolation.
    signed_weights = [
        1 / prod(x - y for j, y in enumerate(factors) if i != j)
        for i, x in enumerate(factors)
    ]
    assert sum(signed_weights) == 0
    normalizer = sum(w for w in signed_weights if w > 0)
    spectra = [
        [(x, abs(w) / normalizer) for x, w in zip(factors, signed_weights) if sign * w > 0]
        for sign in (1, -1)
    ]
    assert all(sum(w for _, w in spectrum) == 1 for spectrum in spectra)

    def modulus(spectrum, time):
        return sum(w * x ** time for x, w in spectrum)

    def viscosity(spectrum):
        return sum(float(w) / -log(float(x)) for x, w in spectrum)

    print('Time  Spectrum A       Spectrum B       Exact difference')
    for time in range(4):
        a, b = (modulus(spectrum, time) for spectrum in spectra)
        assert a == b
        print(f'{time:4d}  {float(a):.12f}     {float(b):.12f}     {a - b}')

    eta_a, eta_b = (viscosity(spectrum) for spectrum in spectra)
    ratio = eta_a / eta_b
    assert ratio > 40000
    print(f'Integrated relaxation A: {eta_a:.6f}')
    print(f'Integrated relaxation B: {eta_b:.6f}')
    print(f'Viscosity ratio A/B: {ratio:.2f}')

    late_a, late_b = (modulus(spectrum, 100) for spectrum in spectra)
    assert late_a - late_b > Fraction(12, 100)
    print(f'Modulus at t=100: A={float(late_a):.8e}, B={float(late_b):.8e}')


if __name__ == '__main__':
    main()
