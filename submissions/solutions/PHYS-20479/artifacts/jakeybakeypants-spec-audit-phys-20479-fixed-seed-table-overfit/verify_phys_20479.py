from itertools import product
from math import sqrt
from random import Random

PUBLIC_SEED = 20479
HELD_OUT_SEEDS = range(PUBLIC_SEED + 1, PUBLIC_SEED + 21)


def cases(seed):
    # Synthetic oxygen uptake for two species, two temperatures, and paired residuals.
    design = list(product((0, 1), (-1, 1), (-1, 1)))
    Random(seed).shuffle(design)
    for case_id, (species, temperature, residual) in enumerate(design):
        uptake = 10 + 3 * species + 2 * temperature + residual
        yield case_id, species, temperature, uptake


def baseline(seed, case_id, species, temperature):
    return 10 + 3 * species + 2 * temperature


public_table = {
    (PUBLIC_SEED, case_id): uptake
    for case_id, species, temperature, uptake in cases(PUBLIC_SEED)
}


def memorizer(seed, case_id, species, temperature):
    return public_table.get((seed, case_id), 10 + 3 * species)


def mse(predict, seeds):
    squared_errors = [
        (predict(seed, case_id, species, temperature) - uptake) ** 2
        for seed in seeds
        for case_id, species, temperature, uptake in cases(seed)
    ]
    return sum(squared_errors) / len(squared_errors)


if __name__ == '__main__':
    public = (mse(baseline, [PUBLIC_SEED]), mse(memorizer, [PUBLIC_SEED]))
    held_out = (mse(baseline, HELD_OUT_SEEDS), mse(memorizer, HELD_OUT_SEEDS))
    assert public == (1.0, 0.0)
    assert held_out == (1.0, 5.0)
    print(f'Public seed (8 cases), RMSE: baseline {sqrt(public[0]):.3f}, memorizer {sqrt(public[1]):.3f}')
    print(f'Held-out seeds (160 cases), RMSE: baseline {sqrt(held_out[0]):.3f}, memorizer {sqrt(held_out[1]):.3f}')
    print('The public-seed winner incurs five times the baseline MSE on unseen seeds.')
