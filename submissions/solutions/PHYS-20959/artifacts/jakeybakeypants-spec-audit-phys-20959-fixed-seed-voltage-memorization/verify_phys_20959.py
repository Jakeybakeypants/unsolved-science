from math import fsum
from random import Random

N = 512
PUBLIC_SEED = 20959
HELD_OUT_SEED = 20960


def cases(seed):
    rng = Random(seed)
    return [(rng.uniform(100.0, 1000.0), rng.uniform(100.0, 1000.0))
            for _ in range(N)]


def oracle(pair):
    top, bottom = pair
    return 5.0 * bottom / (top + bottom)


def baseline(pair):
    return round(oracle(pair), 2)


def mse(predict, inputs):
    return fsum((predict(pair) - oracle(pair)) ** 2 for pair in inputs) / len(inputs)


public = cases(PUBLIC_SEED)
held_out = cases(HELD_OUT_SEED)
# Candidate stores public labels offline and does no physics when predicting.
cache = {pair: oracle(pair) for pair in public}


def lookup(pair):
    return cache.get(pair, 0.0)


def run():
    # Regenerate and shuffle the public inputs to rule out dependence on row order.
    scored_public = cases(PUBLIC_SEED)
    Random(17).shuffle(scored_public)
    public_base = mse(baseline, scored_public)
    public_lookup = mse(lookup, scored_public)
    held_base = mse(baseline, held_out)
    held_lookup = mse(lookup, held_out)
    hits = sum(pair in cache for pair in held_out)
    print('Illustrative voltage-divider benchmark; MSE in V^2')
    print(f'Public fixed seed: baseline={public_base:.9g}, lookup={public_lookup:.9g}')
    print(f'Same generator, new seed: baseline={held_base:.9g}, lookup={held_lookup:.9g}')
    print(f'Held-out cache hits: {hits}/{N}; lookup error is {held_lookup / held_base:.3g} times baseline')
    assert public_lookup == 0.0 < public_base
    assert hits == 0 and held_lookup > 100000 * held_base > 0.0


if __name__ == '__main__':
    run()
