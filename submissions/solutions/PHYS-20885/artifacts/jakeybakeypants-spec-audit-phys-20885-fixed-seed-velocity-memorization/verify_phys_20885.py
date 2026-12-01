from math import atan, fsum, pi, sqrt
from random import Random

STATIONS = tuple(range(-128, 128))
PUBLIC_SEED = 20885
HELD_OUT_SEED = 20886
NOISE_SD = 1.0


def fault_velocity(distance_km):
    return 30.0 * atan(distance_km / 15.0) / pi


def observations(stations, seed):
    rng = Random(seed)
    return tuple(fault_velocity(x) + rng.gauss(0.0, NOISE_SD) for x in stations)


def rmse(predictions, targets):
    return sqrt(fsum((p - t) ** 2 for p, t in zip(predictions, targets, strict=True)) / len(targets))


def main():
    baseline = tuple(fault_velocity(x) for x in STATIONS)
    public_targets = observations(STATIONS, PUBLIC_SEED)
    lookup_table = dict(zip(STATIONS, public_targets, strict=True))
    contestant = tuple(lookup_table[x] for x in STATIONS)

    public_baseline = rmse(baseline, public_targets)
    public_contestant = rmse(contestant, public_targets)
    clean_contestant = rmse(contestant, baseline)
    held_out_scores = []
    for seed in range(HELD_OUT_SEED, HELD_OUT_SEED + 128):
        targets = observations(STATIONS, seed)
        held_out_scores.append((rmse(baseline, targets) ** 2, rmse(contestant, targets) ** 2))
    held_out_baseline = sqrt(fsum(b for b, c in held_out_scores) / len(held_out_scores))
    held_out_contestant = sqrt(fsum(c for b, c in held_out_scores) / len(held_out_scores))

    assert public_contestant == 0.0 < public_baseline
    assert rmse(baseline, baseline) == 0.0 < clean_contestant
    assert held_out_contestant > 1.25 * held_out_baseline

    print('Synthetic fault-velocity benchmark, RMSE in mm/yr')
    print(f'Public seed: baseline {public_baseline:.4f}, lookup {public_contestant:.4f}')
    print(f'Noise-free field: baseline 0.0000, lookup {clean_contestant:.4f}')
    print(f'128 held-out seeds: baseline {held_out_baseline:.4f}, lookup {held_out_contestant:.4f}')
    print(f'Held-out lookup-to-baseline RMSE ratio: {held_out_contestant / held_out_baseline:.3f}')
    print(f'Expected held-out MSE given the frozen table: baseline {NOISE_SD ** 2:.4f}, lookup {NOISE_SD ** 2 + clean_contestant ** 2:.4f}')


if __name__ == '__main__':
    main()
