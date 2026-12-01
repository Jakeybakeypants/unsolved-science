from fractions import Fraction
from math import comb


def report_count_distribution(n, incidence, reporting):
    report_rate = incidence * reporting
    return tuple(
        comb(n, k) * report_rate ** k * (1 - report_rate) ** (n - k)
        for k in range(n + 1)
    )


def main():
    n = 100
    control_incidence = Fraction(1, 5)
    control_reporting = Fraction(1, 2)
    control = report_count_distribution(n, control_incidence, control_reporting)

    beneficial_incidence = Fraction(1, 10)
    harmful_incidence = Fraction(1, 4)
    beneficial = report_count_distribution(n, beneficial_incidence, Fraction(1, 2))
    harmful = report_count_distribution(n, harmful_incidence, Fraction(1, 5))

    assert sum(control) == sum(beneficial) == sum(harmful) == 1
    total_variation = sum(abs(a - b) for a, b in zip(beneficial, harmful)) / 2
    assert total_variation == 0
    control_mean = sum(k * p for k, p in enumerate(control))
    treatment_mean = sum(k * p for k, p in enumerate(beneficial))
    assert control_mean == 10 and treatment_mean == 5

    beneficial_effect = beneficial_incidence - control_incidence
    harmful_effect = harmful_incidence - control_incidence
    assert beneficial_effect == Fraction(-1, 10)
    assert harmful_effect == Fraction(1, 20)
    print(f'Per {n} participants per arm, expected reports fall from {control_mean} to {treatment_mean} in both worlds.')
    print(f'Total variation distance between the full treatment report-count distributions: {total_variation}.')
    print('The control distribution is shared, so the independent-arm joint report-count laws are identical.')
    print(f'True incidence effects: {float(100 * beneficial_effect):+.0f} and {float(100 * harmful_effect):+.0f} percentage points.')


if __name__ == '__main__':
    main()
