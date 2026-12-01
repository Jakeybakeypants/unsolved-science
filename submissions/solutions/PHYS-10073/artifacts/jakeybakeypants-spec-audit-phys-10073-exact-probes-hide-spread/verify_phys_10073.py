from fractions import Fraction
from math import prod


def main():
    reference = Fraction(1, 1000)
    amplitude = Fraction(9, 10)
    tolerance = Fraction(1, 10)
    probe_frequencies = tuple(Fraction(10**power) for power in range(4))
    withheld_frequency = Fraction(50)

    def probe_polynomial(frequency):
        return prod(frequency - probe for probe in probe_frequencies)

    normalization = probe_polynomial(withheld_frequency)
    assert normalization != 0

    def ratios(frequency):
        k = (probe_polynomial(frequency) / normalization) ** 2
        bump = 2 * k / (1 + k * k)
        # Since (k - 1)**2 >= 0, the bump is between zero and one.
        assert 0 <= bump <= 1
        return tuple(reference * (1 + sign * amplitude * bump) for sign in (-1, 1))

    for frequency in probe_frequencies:
        assert ratios(frequency) == (reference, reference)
    print(f'Both material ratios equal {reference} at all {len(probe_frequencies)} exact probes over a 1000-fold frequency range.')

    low, high = ratios(withheld_frequency)
    pooled_mean = (low + high) / 2
    assert low > 0 and pooled_mean == reference
    assert high / low == 19
    # A common center with relative tolerance t exists only if high/low <= (1+t)/(1-t).
    allowed_spread = (1 + tolerance) / (1 - tolerance)
    assert high / low > allowed_spread
    minimum_tolerance = (high - low) / (high + low)
    assert minimum_tolerance == amplitude

    # At unit sound speed, wavelength is 1/f and mean free path is wavelength/ratio.
    wavelength = 1 / withheld_frequency
    mean_free_paths = tuple(wavelength / ratio for ratio in (low, high))
    assert all(path > wavelength for path in mean_free_paths)
    assert tuple(wavelength / path for path in mean_free_paths) == (low, high)
    print(f'At withheld frequency {withheld_frequency}, the ratios are {low} and {high}.')
    print(f'The pooled mean is still exactly {pooled_mean}, but the material spread is {high / low}-fold.')
    print(f'Any common center needs at least {100 * minimum_tolerance}% relative tolerance. An illustrative 10% rule allows a spread of only {allowed_spread}.')


if __name__ == '__main__':
    main()
