from fractions import Fraction
from math import comb


def binomial_pmf(n, probability):
    return [comb(n, k) * probability**k * (1 - probability)**(n - k)
            for k in range(n + 1)]


def main():
    n = 100
    # Independent marine sites, one assay per site, no false positives.
    # Each pair contains occupancy and detection conditional on occupancy.
    models = [(Fraction(1, 5), Fraction(1)),
              (Fraction(4, 5), Fraction(1, 4))]
    probabilities = [occupancy * detection for occupancy, detection in models]
    first, second = [binomial_pmf(n, p) for p in probabilities]
    assert sum(first) == sum(second) == 1
    total_variation = sum(abs(a - b) for a, b in zip(first, second)) / 2
    occupancy_gap = abs(models[0][0] - models[1][0])
    assert total_variation == 0 and occupancy_gap == Fraction(3, 5)
    # Two assays at each site share its occupancy state and are conditionally independent.
    double_positive = [occupancy * detection**2 for occupancy, detection in models]
    assert double_positive == [Fraction(1, 5), Fraction(1, 20)]
    print(f'Single-assay positive probabilities: {probabilities[0]} and {probabilities[1]}')
    print(f'Total variation across all {n + 1} count outcomes: {total_variation}')
    print(f'Occupancy gap: {occupancy_gap} (60 percentage points)')
    print(f'Minimum worst-case expected absolute occupancy error: at least {occupancy_gap / 2}')
    print(f'Two-assay double-positive probabilities: {double_positive[0]} and {double_positive[1]}')


if __name__ == '__main__':
    main()
