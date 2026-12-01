from fractions import Fraction as F
from math import exp


def instantaneous_modulus(spectrum):
    return sum(g for g, tau in spectrum)


def steady_viscosity(spectrum):
    return sum(g * tau for g, tau in spectrum)


def relaxation_modulus(spectrum, time):
    return sum(float(g) * exp(-float(time / tau)) for g, tau in spectrum)


def main():
    # Passive generalized Maxwell spectra: (modulus in Pa, time in s).
    a = ((F(1000), F(1)),)
    b = ((F(1000000, 1001), F(1, 1000)), (F(1000, 1001), F(1000)))
    assert all(g > 0 and tau > 0 for spectrum in (a, b) for g, tau in spectrum)
    g0_a, g0_b = map(instantaneous_modulus, (a, b))
    eta_a, eta_b = map(steady_viscosity, (a, b))
    assert g0_a == g0_b == F(1000)
    assert eta_a == eta_b == F(1000)
    print(f'Exact match: G(0+) = {g0_a} Pa; zero-shear viscosity = {eta_a} Pa s')
    for rate in (F(1, 10000), F(1, 1000), F(1, 100), F(1, 10)):
        stress_a, stress_b = eta_a * rate, eta_b * rate
        assert stress_a == stress_b
        print(f'Exact steady stress match at rate {rate} per s: {stress_a} Pa')
    ga, gb = (relaxation_modulus(spectrum, F(1)) for spectrum in (a, b))
    cutoff = float(g0_a) / 10
    assert ga > cutoff > gb > 0
    assert ga / gb > 350
    print(f'At 1 s: G_A = {ga:.6f} Pa, G_B = {gb:.6f} Pa; ratio = {ga / gb:.3f}')
    print(f'Is more than 10 percent of the initial modulus retained? A: {ga > cutoff}; B: {gb > cutoff}')
    print('The shared measurements cannot settle the transient claim, even at zero tolerance.')


if __name__ == '__main__':
    main()
