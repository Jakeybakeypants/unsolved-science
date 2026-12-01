from collections import Counter
from fractions import Fraction
from math import comb


def phase_statistics(phase, readings):
    counts = Counter(zip(phase, readings))
    n = len(phase)
    half = n // 2
    assert Counter(phase) == Counter(readings) == {0: half, 1: half}
    overlap = counts[1, 1]
    agreement = Fraction(counts[0, 0] + counts[1, 1], n)
    observed_weight = comb(half, overlap) ** 2
    tail_weight = sum(
        weight for k in range(half + 1)
        if (weight := comb(half, k) ** 2) <= observed_weight
    )
    return agreement, Fraction(tail_weight, comb(n, half))


def main():
    phase = (0, 1) * 12
    reference = phase
    phase_blind = (0, 0, 1, 1) * 6
    assert Counter(reference) == Counter(phase_blind)
    histogram_distance = sum(
        abs(Counter(reference)[value] - Counter(phase_blind)[value])
        for value in (0, 1)
    )
    locked_agreement, locked_p = phase_statistics(phase, reference)
    blind_agreement, blind_p = phase_statistics(phase, phase_blind)
    assert histogram_distance == 0
    assert (locked_agreement, locked_p) == (1, Fraction(1, 1352078))
    assert (blind_agreement, blind_p) == (Fraction(1, 2), 1)
    print(f'Exact pooled histogram L1 distance: {histogram_distance}')
    print(f'Phase-locked readings: agreement={locked_agreement}, exact p={locked_p}')
    print(f'Phase-blind readings: agreement={blind_agreement}, exact p={blind_p}')
    print('The p-values use a fixed-margin exchangeability null on synthetic data.')


if __name__ == '__main__':
    main()
