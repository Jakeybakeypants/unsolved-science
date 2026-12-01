from fractions import Fraction
from itertools import product


def mean(values):
    return Fraction(sum(values), len(values))


def main():
    # Each row gives computer assistance status and observed task success.
    observed = ((0, 0), (0, 1), (1, 0), (1, 1))
    observed_gap = mean([y for a, y in observed if a == 1]) - mean([y for a, y in observed if a == 0])
    effects = {}
    for missing in product((0, 1), repeat=len(observed)):
        outcomes = tuple(
            (y, other) if a == 0 else (other, y)
            for (a, y), other in zip(observed, missing)
        )
        reconstructed = tuple((a, pair[a]) for (a, _), pair in zip(observed, outcomes))
        assert reconstructed == observed
        effect = mean([y1 - y0 for y0, y1 in outcomes])
        effects.setdefault(effect, outcomes)

    low, high = min(effects), max(effects)
    assert observed_gap == 0
    assert (low, high) == (Fraction(-1, 2), Fraction(1, 2))
    print(f'Identical observed data in all {2 ** len(observed)} completions: {observed}')
    print(f'Exact observed success gap: {observed_gap}')
    print(f'Compatible exact causal effects: {", ".join(map(str, sorted(effects)))}')
    print(f'Witness for effect {low}: {effects[low]}')
    print(f'Witness for effect {high}: {effects[high]}')
    print(f'Width of the sharp causal bounds: {high - low}')


if __name__ == '__main__':
    main()
