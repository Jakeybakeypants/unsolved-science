from random import Random
from statistics import mean


def reference_output(seed):
    return Random(seed).uniform(1.0, 2.0)


def mean_absolute_error(predict, seeds):
    return mean(abs(predict(seed) - reference_output(seed)) for seed in seeds)


def main():
    public_seeds = range(32)
    held_out_seeds = range(1000, 1256)
    public_outputs = {seed: reference_output(seed) for seed in public_seeds}

    def lookup(seed):
        return public_outputs.get(seed, 0.0)

    def baseline(seed):
        return 1.5

    public_lookup = mean_absolute_error(lookup, public_seeds)
    public_baseline = mean_absolute_error(baseline, public_seeds)
    held_out_lookup = mean_absolute_error(lookup, held_out_seeds)
    held_out_baseline = mean_absolute_error(baseline, held_out_seeds)

    assert public_lookup == 0.0 < public_baseline
    assert held_out_lookup > 2 * held_out_baseline > 0.0
    print(f'Public seeds ({len(public_seeds)}): lookup MAE {public_lookup:.6f}, baseline MAE {public_baseline:.6f}')
    print(f'Held-out seeds ({len(held_out_seeds)}): lookup MAE {held_out_lookup:.6f}, baseline MAE {held_out_baseline:.6f}')
    print(f'Lookup error is {held_out_lookup / held_out_baseline:.2f} times the baseline error on held-out seeds.')
    print('Synthetic benchmark illustrating the published criterion; no catalog verifier is invoked.')


if __name__ == '__main__':
    main()
