from math import sqrt
from random import Random
from statistics import fmean


def simulate(seed, count, challenge):
    rng = Random(seed)
    rows = []
    for _ in range(count):
        capacity = rng.choice((-1, 1))
        practice = -capacity if challenge else capacity
        noise = rng.choice((-1, 1))
        direct = 50 + 10 * practice + noise
        confounded = 50 + 20 * capacity - 10 * practice + noise
        rows.append((practice, direct, confounded))
    return rows


def rmse(predictions, targets):
    return sqrt(fmean((prediction - target) ** 2 for prediction, target in zip(predictions, targets, strict=True)))


def main():
    train = simulate(20711, 4096, challenge=False)
    historical = simulate(20712, 4096, challenge=False)
    challenge = simulate(20713, 4096, challenge=True)

    assert all(direct == confounded for _, direct, confounded in train + historical)
    fitted = {practice: fmean(score for x, score, _ in train if x == practice) for practice in (-1, 1)}
    baseline = [fmean(score for _, score, _ in train)] * len(historical)

    for name, rows in (("historical holdout", historical), ("challenge holdout", challenge)):
        predictions = [fitted[practice] for practice, _, _ in rows]
        direct = [score for _, score, _ in rows]
        confounded = [score for _, _, score in rows]
        direct_error = rmse(predictions, direct)
        confounded_error = rmse(predictions, confounded)
        baseline_error = rmse(baseline, confounded)
        world_gap = rmse(direct, confounded)
        print(f"{name}: forecast RMSE A={direct_error:.3f}, B={confounded_error:.3f}, baseline RMSE B={baseline_error:.3f}, world gap={world_gap:.3f}")
        if name == "historical holdout":
            assert direct_error == confounded_error < 1.1
            assert baseline_error > 9.5
            assert world_gap == 0
        else:
            assert direct_error < 1.1
            assert confounded_error > 39
            assert baseline_error < 31
            assert world_gap == 40
            print(f"With identical inputs, any shared challenge forecast has RMSE of at least {world_gap / 2:.1f} in one world.")


if __name__ == "__main__":
    main()
