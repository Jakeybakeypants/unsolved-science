from math import exp

R = 8.314462618
STATES = ((0, 0), (0, 1), (1, 0), (1, 1))
TEMPERATURES = range(220, 381)
WAVELENGTHS = range(400, 651)


def populations(temperature, fixed_contact=None):
    delta_g = 10000.0 - 35.0 * temperature
    weights = [
        exp(-(delta_g * (torsion + contact) + 3500.0 * (torsion != contact))
            / (R * temperature))
        if fixed_contact is None or contact == fixed_contact else 0.0
        for torsion, contact in STATES
    ]
    total = sum(weights)
    return [weight / total for weight in weights]


def band(wavelength, bit):
    center = (450.0, 520.0)[bit]
    return 0.05 + 0.8 * exp(-0.5 * ((wavelength - center) / 18.0) ** 2)


def absorbance(probabilities, wavelength, driver):
    return sum(p * band(wavelength, state[driver])
               for p, state in zip(probabilities, STATES))


def marginal(probabilities, bit):
    return sum(p * state[bit] for p, state in zip(probabilities, STATES))


def main():
    optical_gap = 0.0
    column_gap = 0.0
    for temperature in TEMPERATURES:
        p = populations(temperature)
        assert min(p) > 0.0
        column_gap = max(column_gap, abs(marginal(p, 0) - marginal(p, 1)))
        for wavelength in WAVELENGTHS:
            optical_gap = max(optical_gap, abs(absorbance(p, wavelength, 0)
                                               - absorbance(p, wavelength, 1)))

    before = absorbance(populations(220), 520, 0)
    after = absorbance(populations(380), 520, 0)
    shift = after - before
    fixed = populations(380, fixed_contact=0)
    torsion_signal = absorbance(fixed, 520, 0)
    contact_signal = absorbance(fixed, 520, 1)
    fixed_gap = abs(torsion_signal - contact_signal)
    assert shift > 0.50 and optical_gap < 1e-12 and column_gap < 1e-12
    assert 0.38 < fixed_gap < 0.40 and marginal(fixed, 0) > 0.45
    print(f'Unconstrained thermochromic change at 520 nm: {shift:.6f} AU')
    print(f'Max mechanism spectral difference over 40411 grid points: {optical_gap:.3e} AU')
    print(f'Max difference between torsion and contact population columns: {column_gap:.3e}')
    print(f'Fixed-contact test at 380 K: torsion={torsion_signal:.6f} AU, contact={contact_signal:.6f} AU, gap={fixed_gap:.6f} AU')


if __name__ == '__main__':
    main()
