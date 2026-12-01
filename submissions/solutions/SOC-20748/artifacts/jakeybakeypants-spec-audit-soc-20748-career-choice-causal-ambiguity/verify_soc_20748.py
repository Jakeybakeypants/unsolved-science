from collections import Counter
from fractions import Fraction


def observed_counts(rows):
    return Counter((purpose, (civilian_if_low, military_if_high)[purpose])
                   for purpose, civilian_if_low, military_if_high in rows)


def causal_effect(rows):
    return Fraction(sum(high - low for _, low, high in rows), len(rows))


def main():
    # Each tuple holds observed purpose exposure and two potential outcomes.
    # An outcome of 1 means the engineer chooses a military career.
    # Each row represents one equally probable member of the population.
    positive = [(0, 0, 0), (0, 0, 1), (0, 0, 1), (0, 1, 1),
                (1, 0, 0), (1, 0, 1), (1, 0, 1), (1, 1, 1)]
    negative = [(0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 1, 0),
                (1, 1, 0), (1, 1, 1), (1, 1, 1), (1, 1, 1)]
    first = observed_counts(positive)
    second = observed_counts(negative)
    cells = [(0, 0), (0, 1), (1, 0), (1, 1)]
    assert first == second == Counter({(0, 0): 3, (0, 1): 1, (1, 0): 1, (1, 1): 3})
    observed_gap = Fraction(first[1, 1], first[1, 0] + first[1, 1]) - Fraction(first[0, 1], first[0, 0] + first[0, 1])
    distance = sum(abs(Fraction(first[cell], len(positive)) - Fraction(second[cell], len(negative))) for cell in cells) / 2
    positive_effect = causal_effect(positive)
    negative_effect = causal_effect(negative)
    assert observed_gap == Fraction(1, 2)
    assert distance == 0
    assert (positive_effect, negative_effect) == (Fraction(1, 2), Fraction(-1, 4))
    print('Observed joint counts in cell order (0,0), (0,1), (1,0), (1,1):', [first[cell] for cell in cells])
    print('Total variation between observable distributions:', distance)
    print(f'Observed military choice gap in both worlds: {100 * observed_gap:+.0f} percentage points')
    print(f'Interventional effect in world A: {100 * positive_effect:+.0f} percentage points')
    print(f'Interventional effect in world B: {100 * negative_effect:+.0f} percentage points')
    print(f'Observationally indistinguishable effects differ by {100 * (positive_effect - negative_effect):.0f} percentage points')


if __name__ == '__main__':
    main()
