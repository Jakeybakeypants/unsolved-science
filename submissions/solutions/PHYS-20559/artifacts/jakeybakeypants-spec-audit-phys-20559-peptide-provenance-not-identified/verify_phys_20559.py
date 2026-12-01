from fractions import Fraction
from math import comb


def observed_marker_rate(endogenous_fraction, endogenous_rate, contaminant_rate):
    return endogenous_fraction * endogenous_rate + (1 - endogenous_fraction) * contaminant_rate


def count_distribution(n, rate):
    return [comb(n, k) * rate**k * (1 - rate)**(n - k) for k in range(n + 1)]


def main():
    # Both sources yield the same peptide sequence. Spectra conditional on
    # modification state have the same distribution regardless of origin.
    n = 64
    contaminant_rate = Fraction(1, 8)
    worlds = [(Fraction(3, 4), Fraction(3, 8)), (Fraction(1, 4), Fraction(7, 8))]
    rates = []
    laws = []
    for name, (fraction, endogenous_rate) in zip('AB', worlds):
        assert endogenous_rate > contaminant_rate
        rate = observed_marker_rate(fraction, endogenous_rate, contaminant_rate)
        rates.append(rate)
        laws.append(count_distribution(n, rate))
        print(f'World {name}: endogenous fraction={fraction}, endogenous marker rate={endogenous_rate}, observed marker rate={rate}')
    a, b = laws
    assert sum(a) == sum(b) == 1
    tv = sum(abs(x - y) for x, y in zip(a, b)) / 2
    best_accuracy = (1 + tv) / 2
    gap = abs(worlds[0][0] - worlds[1][0])
    error_floor = gap / 2
    assert rates[0] == rates[1] == Fraction(5, 16)
    assert tv == 0 and best_accuracy == Fraction(1, 2)
    assert error_floor == Fraction(1, 4)
    print(f'Exact total variation across all {n + 1} possible marker counts: {tv}')
    print(f'Best balanced accuracy for deciding which source is the majority: {float(best_accuracy):.1%}')
    print(f'Minimum worst-case expected absolute error in endogenous fraction: {float(error_floor):.0%} (25 percentage points)')
    print('The same per-observation law gives the same full data law at every sample size in this model.')


if __name__ == '__main__':
    main()
