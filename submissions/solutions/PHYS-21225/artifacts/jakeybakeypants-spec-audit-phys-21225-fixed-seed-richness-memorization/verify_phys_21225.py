from random import Random
from statistics import mean

SPECIES = 100


def survey(seed):
    rng = Random(seed)
    mask = 0
    richness = 0
    for species in range(SPECIES):
        present = rng.random() < 0.5
        detected = rng.random() < 0.5
        richness += present
        if present and detected:
            mask |= 1 << species
    return mask, richness


def baseline(mask):
    detected = mask.bit_count()
    return detected + (SPECIES - detected) / 3


def mse(predict, cases):
    return mean((predict(mask) - truth) ** 2 for mask, truth in cases)


def main():
    public = [survey(seed) for seed in range(128)]
    holdout = [survey(seed) for seed in range(10000, 14096)]
    lookup = dict(public)
    assert len(lookup) == len(public)
    assert not any(mask in lookup for mask, _ in holdout)

    def memorizer(mask):
        return lookup.get(mask, mask.bit_count())

    public_base = mse(baseline, public)
    public_memo = mse(memorizer, public)
    holdout_base = mse(baseline, holdout)
    holdout_memo = mse(memorizer, holdout)
    print('Species-richness MSE; lower is better')
    print(f'Public cases: baseline={public_base:.3f}, lookup={public_memo:.3f}')
    print(f'Unseen cases: baseline={holdout_base:.3f}, lookup={holdout_memo:.3f}')
    print(f'Unseen error ratio, lookup / baseline: {holdout_memo / holdout_base:.2f}x')
    print('Population MSE: Bayes baseline=16.667, count-only fallback=643.750')
    assert public_memo == 0 < public_base
    assert holdout_memo > 20 * holdout_base


if __name__ == '__main__':
    main()
