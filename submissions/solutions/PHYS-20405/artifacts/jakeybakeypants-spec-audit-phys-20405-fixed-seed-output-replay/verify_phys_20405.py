from math import exp, sqrt
from random import Random


def cases(seed):
    rng = Random(seed)
    return [(rng.randrange(10000, 30001) / 10000,
             rng.randrange(500000, 1000001) / 1000000)
            for _ in range(128)]


def reference(case):
    emissions, removal = case
    # Concentration after one time unit in a well-mixed box initially at zero.
    return emissions * (1 - exp(-removal)) / removal


def baseline(case):
    emissions, removal = case
    concentration = 0.0
    for _ in range(100):
        concentration += (emissions - removal * concentration) / 100
    return concentration


def rmse(predict, batch):
    return sqrt(sum((predict(case) - reference(case)) ** 2
                    for case in batch) / len(batch))


def main():
    public = cases(20405)
    holdout = cases(20406)
    # Construct the replay artifact before any scoring.
    cached_outputs = {case: reference(case) for case in public}

    def replay(case):
        return cached_outputs.get(case, 0.0)

    public_baseline = rmse(baseline, public)
    public_replay = rmse(replay, public)
    holdout_baseline = rmse(baseline, holdout)
    holdout_replay = rmse(replay, holdout)
    hits = sum(case in cached_outputs for case in holdout)
    print(f'Public RMSE: baseline={public_baseline:.6f}, replay={public_replay:.6f}')
    print(f'Holdout RMSE: baseline={holdout_baseline:.6f}, replay={holdout_replay:.6f}')
    print(f'Holdout cache hits: {hits}/{len(holdout)}')
    print(f'Holdout error ratio: {holdout_replay / holdout_baseline:.1f}x baseline')
    assert rmse(replay, cases(20405)) == public_replay == 0.0 < public_baseline
    assert hits == 0 and holdout_replay > 100 * holdout_baseline > 0.0


if __name__ == '__main__':
    main()
