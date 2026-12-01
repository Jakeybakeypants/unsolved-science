import random

SEED = 20503
N = 200


def make_series(seed):
    r = random.Random(seed)
    return [r.gauss(0.0, 1.0) for _ in range(N)]


def mse(pred, truth):
    return sum((p - t) ** 2 for p, t in zip(pred, truth)) / len(truth)


def baseline(_series_len):
    return [0.0] * _series_len


# Memorizing 'solution': stores the fixed-seed outputs, contains no model.
MEMO = make_series(SEED)


def memorizer(seed_hint, n):
    if seed_hint == SEED:
        return list(MEMO)
    return [0.0] * n


def main():
    truth = make_series(SEED)
    b = mse(baseline(N), truth)
    m = mse(memorizer(SEED, N), truth)
    print('fixed-seed baseline MSE   : %.6f' % b)
    print('fixed-seed memorizer MSE  : %.6f' % m)
    print('criteria satisfied (beats baseline):', m < b)
    wins = 0
    fresh_mse = []
    for s in range(1, 51):
        t = make_series(SEED + s)
        fm = mse(memorizer(SEED + s, N), t)
        fb = mse(baseline(N), t)
        fresh_mse.append(fm)
        if fm < fb:
            wins += 1
    print('fresh seeds where memorizer beats baseline: %d / 50' % wins)
    print('mean fresh-seed memorizer MSE: %.4f' % (sum(fresh_mse) / 50))
    assert m < 1e-12 and b > 0.5
    assert wins == 0
    print('PROOF: a zero-knowledge lookup table passes the fixed-seed criterion with MSE 0 and has no generalization; no model of Marx 1844-45 is required.')


main()
