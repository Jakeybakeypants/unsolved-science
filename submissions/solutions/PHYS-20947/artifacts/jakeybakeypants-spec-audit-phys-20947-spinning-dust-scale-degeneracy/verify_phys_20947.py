from fractions import Fraction as F


def spectral_key(radius, temperature, count, dipole):
    # Fixed-density spherical grains: I is proportional to radius**5.
    inertia = radius**5
    q = inertia / temperature
    # For x = frequency / reference frequency, the thermal rotor spectrum is
    # A * x**6 * exp(-b * x**2), with a common positive normalization omitted.
    # Store A squared to check equality exactly with rational arithmetic.
    amplitude_squared = count**2 * dipole**4 * q**3
    b = 3 * q
    return amplitude_squared, b


def main():
    # Temperatures and radii are in units of the first population's values.
    a = (F(1), F(1), F(1), F(1))
    b = (F(2), F(32), F(1), F(1))
    key_a = spectral_key(*a)
    key_b = spectral_key(*b)
    assert a[0] != b[0] and a[1] != b[1]
    assert key_a == key_b == (F(1), F(3))
    # The logarithmic derivative for x > 0 is 6/x - 2*b*x.
    peak_squared_a = F(3) / key_a[1]
    peak_squared_b = F(3) / key_b[1]
    assert peak_squared_a == peak_squared_b == 1
    print(f'Radius ratio: {b[0] / a[0]}; inertia ratio: {(b[0] / a[0])**5}')
    print(f'Rotational temperature ratio: {b[1] / a[1]}')
    print(f'Exact (amplitude squared, exponent coefficient): {tuple(map(str, key_a))} for both models')
    print('Squared peak frequency in reference units: 1 for both models')
    print('Spectral residual: identically zero at every positive frequency, not just at sampled channels')


if __name__ == '__main__':
    main()
