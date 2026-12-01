from math import exp
from random import Random
from statistics import fmean


def poisson_count(rng, mean):
    threshold = exp(-mean)
    product = rng.random()
    count = 0
    while product > threshold:
        product *= rng.random()
        count += 1
    return count


def spectrum_counts(seed, means):
    rng = Random(seed)
    return tuple(poisson_count(rng, mean) for mean in means)


def mse(prediction, target):
    return fmean((predicted - observed) ** 2 for predicted, observed in zip(prediction, target, strict=True))


def main():
    # A synthetic EBIT spectrum with two broadened lines and a flat background.
    means = tuple(
        4 + 24 * exp(-0.5 * ((channel - 51) / 4) ** 2)
        + 17 * exp(-0.5 * ((channel - 61) / 5) ** 2)
        for channel in range(128)
    )
    fixed_target = spectrum_counts(20847, means)
    physical_baseline = means
    # The replay predictor stores the fixed target and takes no physical inputs.
    replay_prediction = fixed_target
    fixed_baseline_mse = mse(physical_baseline, fixed_target)
    fixed_replay_mse = mse(replay_prediction, fixed_target)
    # For fresh Poisson counts, expected squared error is variance plus squared bias.
    fresh_baseline_mse = fmean(means)
    fresh_replay_mse = fresh_baseline_mse + mse(replay_prediction, means)
    assert fixed_replay_mse == 0 < fixed_baseline_mse
    assert fresh_replay_mse > fresh_baseline_mse
    print('Synthetic counterexample for fixed-seed scoring with a recoverable target')
    print(f'Fixed-seed MSE: physical baseline {fixed_baseline_mse:.6f}, replay {fixed_replay_mse:.6f}')
    print(f'Expected MSE on fresh counts: physical baseline {fresh_baseline_mse:.6f}, replay {fresh_replay_mse:.6f}')
    print(f'Replay increases expected fresh-count MSE by {100 * (fresh_replay_mse / fresh_baseline_mse - 1):.2f}%')


if __name__ == '__main__':
    main()
