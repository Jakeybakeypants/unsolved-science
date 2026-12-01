from fractions import Fraction
from math import prod


def mass_over_extremality_scale(t, probes, deformed):
    baseline = Fraction(3, 4)
    if not deformed:
        return baseline
    polynomial = prod((t - probe) ** 4 for probe in probes)
    return baseline + Fraction(1, 2) * polynomial / (1 + polynomial)


def main():
    probes = tuple(Fraction(i) for i in range(1, 9))
    threshold = Fraction(1)
    baseline = [mass_over_extremality_scale(t, probes, False) for t in probes]
    deformed = [mass_over_extremality_scale(t, probes, True) for t in probes]
    assert baseline == deformed
    assert all(ratio < threshold for ratio in deformed)
    witness = probes[-1] + 1
    witness_ratio = mass_over_extremality_scale(witness, probes, True)
    assert witness_ratio > threshold
    # The polynomial is increasing for t above the last probe.
    # At the witness it exceeds one, so the ratio stays above one thereafter.
    witness_polynomial = prod((witness - probe) ** 4 for probe in probes)
    assert witness_polynomial > 1
    # For a nonempty probe set the polynomial is monic of positive degree.
    # Its quotient by one plus itself therefore has limit one.
    baseline_limit = Fraction(3, 4)
    deformed_limit = baseline_limit + Fraction(1, 2)
    assert baseline_limit - threshold == -Fraction(1, 4)
    assert deformed_limit - threshold == Fraction(1, 4)
    print(f'Both profiles pass all {len(probes)} exact probes with ratio {baseline[0]}')
    print(f'At t = {witness}, the deformed ratio is {witness_ratio} > {threshold}')
    print(f'Exact asymptotic margins relative to {threshold}: {baseline_limit - threshold} and +{deformed_limit - threshold}')


if __name__ == '__main__':
    main()
