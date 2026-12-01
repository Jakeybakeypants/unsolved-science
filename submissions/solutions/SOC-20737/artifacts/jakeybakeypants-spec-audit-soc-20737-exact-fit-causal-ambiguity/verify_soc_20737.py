from collections import Counter
from fractions import Fraction
from itertools import product


def main():
    # Illustrative SIU measure: treatment is exposure, outcome is participation.
    # Each row contains the observed treatment and binary outcome for one household.
    observed = ((0, 0), (0, 0), (0, 0), (0, 1),
                (1, 0), (1, 1), (1, 1), (1, 1))
    counts = Counter(observed)
    gap = Fraction(counts[1, 1], 4) - Fraction(counts[0, 1], 4)
    effects = Counter()
    witnesses = {}
    for missing in product((0, 1), repeat=len(observed)):
        # Complete each household's potential outcomes (Y(0), Y(1)).
        schedule = tuple((y, m) if t == 0 else (m, y)
                         for (t, y), m in zip(observed, missing, strict=True))
        recovered = tuple((t, schedule[i][t]) for i, (t, _) in enumerate(observed))
        assert recovered == observed
        effect = Fraction(sum(y1 - y0 for y0, y1 in schedule), len(observed))
        effects[effect] += 1
        witnesses.setdefault(effect, schedule)

    low, high = min(effects), max(effects)
    assert sum(effects.values()) == 256
    assert gap == Fraction(1, 2)
    assert (low, high) == (Fraction(-1, 4), Fraction(3, 4))
    assert len(effects) == 9
    print(f'Observed counts (treatment, outcome): {dict(sorted(counts.items()))}')
    print(f'Exact observed participation gap: {gap}')
    print(f'Compatible schedules: {sum(effects.values())}; distinct causal effects: {len(effects)}')
    print(f'Sharp causal effect bounds: [{low}, {high}]')
    for effect in (low, high):
        print(f'Witness for effect {effect}: {witnesses[effect]}')
    print('Both witnesses recover every observed row exactly, but their causal effects have opposite signs.')


if __name__ == '__main__':
    main()
