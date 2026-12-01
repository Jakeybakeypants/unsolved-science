from cmath import exp
from math import asin, sin, sqrt
from random import Random

COURANT = 0.7
OFFSETS = tuple(range(0, 56, 7))


def cases(seed, count, excluded=()):
    rng = Random(seed)
    seen = set(excluded)
    result = []
    while len(result) < count:
        case = (rng.randrange(100000, 400001), rng.randrange(48, 256))
        if case not in seen:
            seen.add(case)
            result.append(case)
    return result


def reference(case):
    tag, start = case
    k = tag / 1000000
    return tuple(exp(1j * k * (start + j)) for j in OFFSETS)


def yee_baseline(case):
    tag, start = case
    k = tag / 1000000
    numerical_k = 2 * asin(sin(COURANT * k / 2) / COURANT)
    return tuple(exp(1j * numerical_k * (start + j)) for j in OFFSETS)


def rmse(predict, suite):
    squared_error = 0.0
    for case in suite:
        for predicted, exact in zip(predict(case), reference(case), strict=True):
            squared_error += abs(predicted - exact) ** 2
    return sqrt(squared_error / (len(suite) * len(OFFSETS)))


def main():
    public = cases(20228, 48)
    holdout = cases(621, 256, excluded=public)
    table = {case: reference(case) for case in public}
    zero_field = (0j,) * len(OFFSETS)

    def replay(case):
        return table.get(case, zero_field)

    assert not set(public).intersection(holdout)
    public_base, public_replay = rmse(yee_baseline, public), rmse(replay, public)
    holdout_base, holdout_replay = rmse(yee_baseline, holdout), rmse(replay, holdout)
    assert public_replay == 0.0 < public_base
    assert 0.0 < holdout_base < holdout_replay
    assert abs(holdout_replay - 1.0) < 1e-12
    print('Specification witness: 1D Maxwell plane-wave propagation, not a live verifier test')
    print(f'Public fixed seed ({len(public)} cases): Yee RMSE={public_base:.9f}, replay RMSE={public_replay:.9f}')
    print(f'Disjoint holdout ({len(holdout)} cases): Yee RMSE={holdout_base:.9f}, replay RMSE={holdout_replay:.9f}')
    print(f'Replay improves public RMSE by 100 percent and has {holdout_replay / holdout_base:.2f} times the baseline holdout error')
    print('Replay performs no propagation and returns zero at every unseen probe')


if __name__ == '__main__':
    main()
