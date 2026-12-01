from collections import Counter
from fractions import Fraction


def observed(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]


def causal_effect(world):
    return Fraction(sum(y1 - y0 for a, y0, y1 in world), len(world))


def main():
    # A denotes receipt of enhanced disclosure; Y denotes a later claim dispute.
    # Each row gives the factual pair (A, Y) and its multiplicity.
    groups = [(1, 1, 10), (1, 0, 40), (0, 1, 20), (0, 0, 30)]
    protective = []
    harmful = []
    for a, y, n in groups:
        protective.extend([(a, 1, y) if a else (a, y, 0)] * n)
        harmful.extend([(a, 0, y) if a else (a, y, 1)] * n)
    data = observed(protective)
    assert data == observed(harmful)
    counts = Counter(data)
    exposed = counts[1, 0] + counts[1, 1]
    unexposed = counts[0, 0] + counts[0, 1]
    naive = Fraction(counts[1, 1], exposed) - Fraction(counts[0, 1], unexposed)

    # Exhaust all possible totals for the two sets of missing binary outcomes.
    effects = {
        Fraction(counts[1, 1] + missing_y1 - counts[0, 1] - missing_y0, len(data))
        for missing_y1 in range(unexposed + 1)
        for missing_y0 in range(exposed + 1)
    }
    lower, upper = min(effects), max(effects)
    assert naive == Fraction(-1, 5)
    assert lower == causal_effect(protective) == Fraction(-3, 5)
    assert upper == causal_effect(harmful) == Fraction(2, 5)
    assert 0 in effects and len(effects) == 101
    print(f'Identical records in both worlds: {len(data)} of {len(data)}')
    print(f'Observed dispute rates: disclosure {counts[1, 1]}/{exposed}, no disclosure {counts[0, 1]}/{unexposed}')
    print(f'Reproducible crude difference: {float(naive) * 100:+.0f} percentage points')
    print(f'Sharp causal bounds: {float(lower) * 100:+.0f} to {float(upper) * 100:+.0f} percentage points')
    print(f'Both endpoints are attained with identical data; {len(effects)} causal effects are compatible.')


if __name__ == '__main__':
    main()
